"""Read-only project structure and map reference checks."""
import argparse
import json
from pathlib import Path
import sys


def require(root, name):
    path = root / name
    if path.is_symlink() or not path.is_file():
        raise ValueError(f"{name}: expected a regular file")
    return path


def read_json(root, name):
    path = require(root, name)
    try:
        return json.loads(path.read_text(encoding="utf-8-sig"))
    except (ValueError, OSError) as exc:
        raise ValueError(f"{name}: {exc}") from exc


def transfers(data):
    for event in data.get("events", []):
        if event is None:
            continue
        for page in event.get("pages", []):
            for command in page.get("list", []):
                if command.get("code") == 201:
                    mode, target = command["parameters"][:2]
                    if mode not in (0, 1) or type(target) is not int:
                        raise ValueError("invalid transfer")
                    yield target if mode == 0 else None


def validate(root, summary=False):
    if root.is_symlink() or not root.is_dir():
        raise ValueError("Expected an existing project directory")
    require(root, "game.rmmzproject")
    if (root / "data").is_symlink():
        raise ValueError("data: symbolic link")
    system = read_json(root, "data/System.json")
    infos = read_json(root, "data/MapInfos.json")
    if not isinstance(infos, list):
        raise ValueError("data/MapInfos.json: expected an array")
    maps = {}
    references = []
    dynamic = 0
    start = system.get("startMapId") if isinstance(system, dict) else None
    if start is not None:
        references.append(("start", start))
    for index, entry in enumerate(infos):
        if entry is None:
            continue
        number = entry.get("id") if isinstance(entry, dict) else None
        if type(number) is not int or number <= 0:
            raise ValueError(f"data/MapInfos.json: invalid map ID at index {index}")
        name = f"data/Map{number:03d}.json"
        data = read_json(root, name)
        if not summary:
            continue
        if number in maps:
            raise ValueError(f"data/MapInfos.json: duplicate map ID {number}")
        maps[number] = entry.get("name")
        if entry.get("parentId"):
            references.append((f"map {number} parent", entry["parentId"]))
        try:
            for target in transfers(data):
                if target is None:
                    dynamic += 1
                else:
                    references.append((f"map {number} transfer", target))
        except (ValueError, KeyError, TypeError, AttributeError) as exc:
            raise ValueError(f"{name}: invalid map event or transfer") from exc
    if summary:
        first = next(iter(maps), None)
        return dict(first=dict(id=first, name=maps[first]) if maps else None,
                    count=len(maps), start=start, dynamic_transfers=dynamic,
                    unresolved=[f"{label} -> {target}" for label, target in references
                                if type(target) is not int or target not in maps])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("project", type=Path)
    parser.add_argument("--summary", action="store_true", help="Report static map links as JSON")
    args = parser.parse_args()
    try:
        report = validate(args.project, args.summary)
    except (ValueError, OSError) as exc:
        sys.exit(str(exc))
    if args.summary:
        print(json.dumps(report))
        sys.exit(int(bool(report["unresolved"])))
    print("Project structure and map references OK")
