"""Native MZ staging for reviewed 48-pixel plans."""
import copy
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys

from maps import CELL, STEPS, digest, encode, integers, png, publish, require

VALIDATOR = Path(__file__).resolve().parents[2] / ".agents/skills/validate-mz-project/scripts/validate.py"


def snapshot(root):
    result = {}
    for path in sorted(root.rglob("*")):
        relative = path.relative_to(root)
        if relative.parts[0] == ".git":
            continue
        require(not path.is_symlink(), f"symbolic link: {relative}")
        if not path.is_dir():
            require(path.is_file(), f"not a regular file: {relative}")
            result[str(relative)] = digest(path.read_bytes())
    return result


def command(code, *parameters):
    return dict(code=code, indent=0, parameters=list(parameters))


def event(number, item, transfer=None):
    kind = item["kind"]
    x, y = item["at"]
    commands = []
    if transfer:
        commands.append(command(201, 0, *transfer, 0))
    elif kind == "sign":
        commands.append(command(101, "", 0, 0, 2, ""))
        commands.append(command(401, item["text"]))
    commands.append(command(0))
    page = dict(
        conditions=dict(actorId=1, actorValid=False, itemId=1, itemValid=False,
                        selfSwitchCh="A", selfSwitchValid=False, switch1Id=1,
                        switch1Valid=False, switch2Id=1, switch2Valid=False,
                        variableId=1, variableValid=False, variableValue=0),
        image=dict(characterIndex=item.get("index", 0) if kind == "actor" else 0,
                   characterName=item["sheet"] if kind == "actor" else "",
                   direction=10 - item["face"], pattern=1, tileId=0),
        directionFix=True, list=commands, moveFrequency=3, moveSpeed=3, moveType=0,
        moveRoute=dict(list=[dict(code=0, parameters=[])], repeat=True,
                       skippable=False, wait=False),
        priorityType=1, stepAnime=False, through=False, trigger=0, walkAnime=True)
    return dict(id=number, name=kind, note="", pages=[page], x=x, y=y)


def source_location(source, link, tilesets):
    require(source["scrollType"] == 0 and not source["note"].strip(), "unsupported source map")
    require(integers(link["at"], 2) and type(link["face"]) is int and link["face"] in STEPS,
            "invalid source door or face")
    x, y = link["at"]
    dx, dy = STEPS[link["face"]]
    landing = (x - dx, y - dy)
    w, h = source["width"], source["height"]
    for a, b in [(x, y), landing]:
        require(0 <= a < w and 0 <= b < h, f"source outside grid {(a,b)}")
    for e in source["events"]:
        if e:
            require((e["x"], e["y"]) not in [(x, y), landing], "occupied source door or landing")
            require(all(p["moveType"] == 0 and p["trigger"] < 3 for p in e["pages"]),
                    "unsupported moving or automatic source event")
    flags = tilesets[source["tilesetId"]]["flags"]
    for layer in (3, 2, 1, 0):
        tile = source["data"][layer*w*h + landing[1]*w + landing[0]]
        flag = flags[tile]
        if not flag & 16:
            require(not flag & 15, f"blocked or directional landing {landing}")
            return landing
    raise ValueError(f"blocked landing {landing}")


def dedicated_tileset(root, sets, link, name):
    base, tile = link["tileset"], link["tile"]
    require(type(base) is int and 0 < base < len(sets), "invalid base tileset")
    require(type(tile) is int and 1536 <= tile < 1664, "expected A5 floor tile")
    result = copy.deepcopy(sets[base])
    sheet = result["tilesetNames"][4]
    require(sheet and Path(sheet).name == sheet, "missing A5 sheet")
    pixels = png((root / "img/tilesets" / (sheet + ".png")).read_bytes())
    x, y = (tile - 1536) % 8 * CELL, (tile - 1536) // 8 * CELL
    require(x + CELL <= pixels.width and y + CELL <= pixels.height, "tile outside A5")
    require(not pixels.getchannel("A").crop((x, y, x + CELL, y + CELL)).getbbox(),
            "opaque floor tile")
    require(result["flags"][0] & 16, "empty tile must use star passage")
    result["flags"][tile] = 0
    result.update(id=len(sets), name=name)
    return result


def changes(root, plan, files, floor):
    def read(name):
        return json.loads((root / "data" / (name + ".json")).read_text(encoding="utf-8-sig"))

    link = plan["mz"]
    number = link["source"]
    infos, system, sets = read("MapInfos"), read("System"), read("Tilesets")
    require(system.get("tileSize", 48) == CELL, "unsupported MZ tile size")
    require(type(number) is int and 0 < number < len(infos) and infos[number], "invalid source ID")
    for table in (infos, sets):
        require(all(not entry or entry["id"] == i for i, entry in enumerate(table)), "occupied ID")
    plugins = (root / "js/plugins.js").read_text(encoding="utf-8-sig")
    match = re.search(r"var\s+\$plugins\s*=\s*(\[.*\])\s*;?\s*$", plugins, re.S)
    require(match and not any(p["status"] for p in json.loads(match[1])), "unsupported active plugins")
    source_name = f"Map{number:03}"
    source = read(source_name)
    landing = source_location(source, link, sets)
    new_id = len(infos)
    require(new_id <= 999, "map ID exhausted")
    name = plan["name"]
    parallax = "!" + name
    asset = f"img/parallaxes/{parallax}.png"
    target = f"data/Map{new_id:03}.json"
    for path in (asset, target):
        require(not (root / path).exists(), f"occupied destination {path}")
    for filename, data in files.items():
        if filename != "background.png":
            require((root / "img/characters" / filename).read_bytes() == data,
                    f"actor mismatch: {filename}")
    require(sum(e["kind"] == "door" for e in plan["events"]) == 1, "expected one return door")
    sets.append(dedicated_tileset(root, sets, link, name))
    w, h = plan["size"]
    data = [0] * (w * h * 6)
    for x, y in floor:
        data[y*w + x] = link["tile"]
    back = [number, *landing, 10 - link["face"]]
    outbound = [new_id, *plan["arrival"], link["face"]]
    events = [None]
    for e in plan["events"]:
        events.append(event(len(events), e, back if e["kind"] == "door" else None))
    scene = dict(source, data=data, width=w, height=h, displayName=name, events=events,
                 tilesetId=len(sets)-1, scrollType=0, parallaxName=parallax,
                 parallaxLoopX=False, parallaxLoopY=False, parallaxSx=0, parallaxSy=0,
                 parallaxShow=True, encounterList=[], autoplayBgs=False, autoplayBgm=False,
                 specifyBattleback=False, note="")
    if not source["events"]:
        source["events"].append(None)
    require(all(not e or e["id"] == i for i, e in enumerate(source["events"])), "occupied event ID")
    exit_id = len(source["events"])
    source["events"].append(event(exit_id, dict(link, kind="door"), outbound))
    infos.append(dict(id=new_id, name=name, order=max(i["order"] for i in infos if i)+1,
                      parentId=0, expanded=False, scrollX=0, scrollY=0))
    system["versionId"] += 1
    payload = {target: encode(scene), asset: files["background.png"],
               f"data/{source_name}.json": encode(source), "data/System.json": encode(system),
               "data/MapInfos.json": encode(infos), "data/Tilesets.json": encode(sets)}
    return payload, dict(outbound=outbound, back=back, tileset=len(sets)-1,
                         exit=exit_id, events=[e["id"] for e in events[1:]])


def export(args, plan, files, floor):
    root = args.project.resolve(strict=True)
    require((root / "game.rmmzproject").is_file() and not (root / "project.godot").exists(),
            "expected MZ project")
    before = snapshot(root)
    payload, report = changes(root, plan, files, floor)
    hashes = {name: digest(data) for name, data in payload.items()}
    report["changes"] = hashes
    report["receipt"] = digest(encode([before, plan, hashes]))
    if args.action == "preview":
        return report
    require(report["receipt"] == args.receipt, "stale preview")
    for protected in (root, args.revision.resolve()):
        require(protected not in args.output.resolve().parents, "output inside protected input")
    with publish(args.output) as work:
        shutil.copytree(root, work, dirs_exist_ok=True, symlinks=True,
                        ignore=lambda folder, names: [".git"] if Path(folder) == root else [])
        require(snapshot(work) == before, "source changed during copy")
        for name, data in payload.items():
            dest = work / name
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_bytes(data)
        result = subprocess.run([sys.executable, VALIDATOR, work, "--summary"],
                                capture_output=True, text=True)
        require(not result.returncode, result.stderr or result.stdout)
        require(snapshot(work) == {**before, **hashes}, "unexpected candidate changes")
        require(snapshot(root) == before, "source changed during staging")
    return report
