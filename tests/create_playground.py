"""Create the data-only 004 fixture in a new directory outside the studio."""
import argparse
import json
from pathlib import Path
import subprocess


def create(root):
    studio = Path(__file__).resolve().parents[1]
    if root == studio or studio in root.parents:
        raise SystemExit("Choose a new directory outside the studio")
    root.mkdir()
    subprocess.run(["git", "init", "-q", str(root)], check=True)
    (root / "game.rmmzproject").write_text("MZ\n")
    data = root / "data"
    data.mkdir()
    files = {
        "System": dict(gameTitle="Playground", startMapId=1, startX=2, startY=4,
                       switches=[""], variables=[""]),
        "MapInfos": [None, dict(id=1, parentId=0, name="Tavern")],
        "Map001": dict(displayName="Tavern", width=8, height=8, tilesetId=1,
                       events=[None], data=[0] * 384, encounterList=[], note="")
    }
    for name, value in files.items():
        (data / (name + ".json")).write_text(json.dumps(value, separators=(",", ":")) + "\n")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("destination", type=Path)
    create(parser.parse_args().destination.resolve())
