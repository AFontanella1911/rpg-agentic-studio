"""Review illustrated grid maps and prepare disposable RPG Maker MZ candidates."""
import argparse
from collections import deque
from contextlib import contextmanager
import hashlib
import json
from pathlib import Path
import re
import sys
import tempfile

from PIL import Image, ImageDraw

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "asset-studio"))
from studio import read as read_image

CELL = 48
STEPS = {2: (0, 1), 4: (-1, 0), 6: (1, 0), 8: (0, -1)}


def digest(data):
    return hashlib.sha256(data).hexdigest()


def encode(value):
    return (json.dumps(value, ensure_ascii=False, indent=2, sort_keys=True) + "\n").encode()


def require(condition, message):
    if not condition:
        raise ValueError(message)


@contextmanager
def publish(destination):
    require(not destination.exists() and not destination.is_symlink(), "destination exists")
    with tempfile.TemporaryDirectory(dir=destination.parent) as temp:
        work = Path(temp) / "output"
        work.mkdir()
        yield work
        require(not destination.exists() and not destination.is_symlink(), "destination exists")
        work.rename(destination)


def integers(value, length):
    return isinstance(value, list) and len(value) == length and all(type(n) is int for n in value)


def marker(event):
    x, y = event["at"]
    dx, dy = STEPS[event["face"]]
    return x - dx, y - dy


def analyze(plan):
    require(integers(plan["size"], 2), "invalid size")
    w, h = plan["size"]
    require(0 < w <= 256 and 0 < h <= 256 and w*h <= 7000, "invalid dimensions")
    require(re.fullmatch(r"[A-Za-z][A-Za-z0-9_-]{0,47}", plan["name"]), "invalid name")
    require(isinstance(plan["notes"], str), "review notes required")
    floor = set()
    for span in plan["floor"]:
        require(integers(span, 3), f"invalid span {span}")
        y, left, right = span
        require(0 <= y < h and 0 <= left <= right < w, f"out of bounds {span}")
        floor.update((x, y) for x in range(left, right + 1))
    require(integers(plan["arrival"], 2), "invalid arrival")
    start = tuple(plan["arrival"])
    require(start in floor, f"blocked arrival {start}")
    occupied = set()
    for event in plan["events"]:
        require(integers(event["at"], 2), "invalid event position")
        x, y = point = tuple(event["at"])
        require(0 <= x < w and 0 <= y < h, f"event outside grid {point}")
        require(point != start and point not in occupied, f"overlap at {point}")
        occupied.add(point)
        require(type(event["face"]) is int and event["face"] in STEPS, f"invalid face at {point}")
        kind = event["kind"]
        require(kind in ("door", "actor", "sign"), f"invalid event at {point}")
        if kind == "actor":
            require(re.fullmatch(r"[A-Za-z0-9_-]+", event["sheet"]), "invalid character sheet")
            require(type(event["index"]) is int and 0 <= event["index"] < 8, "invalid actor index")
        if kind == "sign":
            require(isinstance(event["text"], str) and event["text"].strip(), "missing sign text")
    free = floor - occupied
    previous = {start: None}
    queue = deque([start])
    while queue:
        x, y = queue.popleft()
        for dx, dy in STEPS.values():
            point = (x + dx, y + dy)
            if point in free and point not in previous:
                previous[point] = (x, y)
                queue.append(point)
    routes = []
    for event in plan["events"]:
        point = marker(event)
        require(point in previous, f"unreachable standing cell {point} for {event['at']}")
        path = []
        while point is not None:
            path.append(point)
            point = previous[point]
        routes.append(path[::-1])
    return floor, free - previous.keys(), {
        "reached": len(previous), "total": len(free), "routes": routes,
    }


def png(data):
    image, count, kind, _ = read_image(data)
    require(kind == "PNG" and count == 1, "expected static PNG")
    return image


def grid(args):
    data = args.image.read_bytes()
    image = png(data).convert("RGB")
    require(image.width % CELL == image.height % CELL == 0, "image dimensions mismatch")
    draw = ImageDraw.Draw(image)
    for y in range(0, image.height, CELL):
        for x in range(0, image.width, CELL):
            draw.rectangle((x, y, x + CELL - 1, y + CELL - 1), outline="white")
            draw.text((x+2, y+1), f"{x//CELL},{y//CELL}", fill="white", stroke_width=1, stroke_fill="black")
    with args.output.open("xb") as target:
        image.save(target, "PNG")
    return dict(sha256=digest(data), size=[image.width // CELL, image.height // CELL])


def read_inputs(plan, image, folder, replay=False):
    data = image.read_bytes()
    require(digest(data) == plan["sha256"], "background hash mismatch")
    background = png(data)
    require(background.size == tuple(n * CELL for n in plan["size"]), "image dimensions mismatch")
    files = {"background.png": data}
    for e in plan["events"]:
        if e["kind"] == "actor":
            name = e["sheet"] + ".png"
            require(name.lower() not in ("background.png", "overlay.png", "clean.png"), "reserved name")
            files[name] = (folder / name).read_bytes()
    hashes = {k: digest(v) for k, v in files.items()}
    if replay:
        require(plan["inputs"] == hashes, "revision input hash mismatch")
    plan["inputs"] = hashes
    return background, files


def center(point):
    return tuple(n * CELL + CELL // 2 for n in point)


def render(plan, background, files, analysis, target):
    floor, isolated, report = analysis
    clean = background.copy()
    for event in plan["events"]:
        if event["kind"] != "actor":
            continue
        sheet = png(files[event["sheet"] + ".png"])
        require(sheet.size == (576, 384), "expected standard 48px eight-character sheet")
        index = event["index"]
        x = (index % 4 * 3 + 1) * CELL
        y = (index // 4 * 4 + (10 - event["face"]) // 2 - 1) * CELL
        frame = sheet.crop((x, y, x + CELL, y + CELL))
        require(frame.getchannel("A").getbbox(), "empty actor frame")
        px, py = event["at"]
        clean.alpha_composite(frame, (px * CELL, py * CELL - 6))
    clean.save(target / "clean.png")
    overlay = clean.convert("RGB")
    draw = ImageDraw.Draw(overlay, "RGBA")
    w, h = plan["size"]
    for y in range(h):
        for x in range(w):
            color = (32, 180, 110, 65) if (x, y) in floor else (200, 45, 50, 95)
            if (x, y) in isolated:
                color = (150, 40, 220, 150)
            left, top = x * CELL, y * CELL
            draw.rectangle((left, top, left + 47, top + 47), color, outline=(255, 255, 255, 115))
            draw.text((left + 2, top + 1), f"{x},{y}", fill="white", stroke_width=1, stroke_fill="black")
    for route in report["routes"]:
        draw.line([center(p) for p in route], fill="cyan", width=4)
    for event in plan["events"]:
        x, y = center(event["at"])
        draw.line([center(marker(event)), (x, y)], fill="gold", width=3)
        draw.text((x, y), event["kind"], anchor="mm", fill="gold", stroke_width=2, stroke_fill="black")
    draw.text(center(plan["arrival"]), "start", anchor="mm", fill="cyan", stroke_width=2, stroke_fill="black")
    overlay.save(target / "overlay.png")


def revision(args):
    saving = args.action == "save"
    path = args.plan if saving else args.revision / "plan.json"
    plan = json.loads(path.read_text(encoding="utf-8"))
    analysis = analyze(plan)
    background, files = read_inputs(plan, args.image if saving else path.parent / "background.png",
                                    path.parent, replay=not saving)
    report = analysis[2]
    if saving or args.action == "replay":
        if saving and plan["parent"] is not None:
            parent = plan["parent"]
            require(re.fullmatch(r"[A-Za-z0-9_-]+", parent), "invalid parent")
            prior = args.output.parent / parent / "plan.json"
            require(prior.is_file(), "missing parent")
            plan["parentSha256"] = digest(prior.read_bytes())
        with publish(args.output) as target:
            for name, data in files.items():
                (target / name).write_bytes(data)
            (target / "plan.json").write_bytes(encode(plan))
            render(plan, background, files, analysis, target)
    elif args.action in ("preview", "stage"):
        from mz import export
        report = export(args, plan, files, analysis[0])
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="action", required=True)
    inspect = commands.add_parser("grid")
    inspect.add_argument("image", type=Path)
    inspect.add_argument("output", type=Path)
    save = commands.add_parser("save")
    save.add_argument("plan", type=Path)
    save.add_argument("image", type=Path)
    save.add_argument("output", type=Path)
    for action in ("check", "replay", "preview", "stage"):
        command = commands.add_parser(action)
        command.add_argument("revision", type=Path)
        if action in ("preview", "stage"):
            command.add_argument("project", type=Path)
        if action == "stage":
            command.add_argument("receipt")
        if action in ("stage", "replay"):
            command.add_argument("output", type=Path)
    args = parser.parse_args()
    print(json.dumps(grid(args) if args.action == "grid" else revision(args)))


if __name__ == "__main__":
    try:
        main()
    except (ValueError, KeyError, TypeError, OSError, IndexError, Image.DecompressionBombError) as error:
        sys.exit(f"Map error: {error}")
