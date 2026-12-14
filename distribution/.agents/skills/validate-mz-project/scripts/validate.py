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


def validate(root):
    if root.is_symlink() or not root.is_dir():
        raise ValueError("Expected an existing project directory")
    require(root, "game.rmmzproject")
    if (root / "data").is_symlink():
        raise ValueError("data: symbolic link")
    read_json(root, "data/System.json")
    infos = read_json(root, "data/MapInfos.json")
    if not isinstance(infos, list):
        raise ValueError("data/MapInfos.json: expected an array")
    for index, entry in enumerate(infos):
        if entry is None:
            continue
        number = entry.get("id") if isinstance(entry, dict) else None
        if type(number) is not int or number <= 0:
            raise ValueError(f"data/MapInfos.json: invalid map ID at index {index}")
        read_json(root, f"data/Map{number:03d}.json")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("project", type=Path)
    try:
        validate(parser.parse_args().project)
    except (ValueError, OSError) as exc:
        sys.exit(str(exc))
    print("Project structure and map references OK")
