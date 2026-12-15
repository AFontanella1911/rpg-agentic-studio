import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "distribution/studio/maps/maps.py"


def fixture():
    return {
        "name": "Crossing", "size": [5, 3], "arrival": [0, 1],
        "floor": [[y, x, x + 1] for y in range(3) for x in (0, 3)],
        "events": [], "notes": "Check the gap", "parent": None,
    }


def event(kind, x, y, facing=8):
    return {"kind": kind, "at": [x, y], "face": facing}


class Maps(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.plan = fixture()
        self.image = self.root / "art.png"
        Image.new("RGB", (240, 144), "tan").save(self.image)
        Image.new("RGBA", (576, 384), "blue").save(self.root / "People.png")

    def cli(self, *args, error=None):
        out = subprocess.run([sys.executable, SCRIPT, *args], cwd=self.root,
                             text=True, capture_output=True)
        if error:
            self.assertNotEqual(out.returncode, 0)
            self.assertIn(error, out.stderr)
            self.assertNotIn("Traceback", out.stderr)
        else:
            self.assertEqual(out.returncode, 0, out.stderr)
            return json.loads(out.stdout)

    def save(self, name="first", **kwargs):
        self.plan["sha256"] = hashlib.sha256(self.image.read_bytes()).hexdigest()
        (self.root / "plan.json").write_text(json.dumps(self.plan))
        return self.cli("save", "plan.json", "art.png", name, **kwargs)

    def test_connectivity_and_overlay(self):
        for name, counts in [("wall", (6, 12)), ("open", (13, 13)), ("guard", (6, 12))]:
            if name == "open":
                self.plan["floor"].append([1, 2, 2])
            if name == "guard":
                self.plan["events"] = [dict(event("actor", 2, 1, 6), sheet="People", index=0)]
            report = self.save(name)
            self.assertEqual((report["reached"], report["total"]), counts)
            with Image.open(self.root / name / "overlay.png") as im:
                self.assertEqual(im.getpixel((75, 35)) == im.getpixel((171, 35)), name == "open")
            self.plan["parent"] = name

    def test_invalid_inputs(self):
        self.plan["arrival"] = [2, 1]
        self.save(error="arrival")
        self.plan["arrival"] = [0, 1]
        self.plan["events"] = [event("door", 1, 0, 7)]
        self.save(error="face")
        self.plan["events"] = [event("door", 1, 0)] * 2
        self.save(error="overlap")
        self.plan["events"] = [event("door", 4, 0)]
        self.save(error="unreachable")
        self.plan["events"] = []
        Image.new("RGB", (241, 144)).save(self.image)
        self.save(error="dimensions")
        self.assertFalse((self.root / "first").exists())

    def test_revision(self):
        self.save()
        self.save(error="exists")
        self.plan["parent"] = "missing"
        self.save("second", error="parent")
        Image.new("RGB", (240, 144), "white").save(self.image)
        self.cli("save", "plan.json", "art.png", "changed", error="hash")
        self.cli("replay", "first", "restored")
        for name in ("clean.png", "overlay.png", "plan.json"):
            self.assertEqual((self.root / "first" / name).read_bytes(),
                             (self.root / "restored" / name).read_bytes())
        (self.root / "first/background.png").write_bytes(self.image.read_bytes())
        self.cli("check", "first", error="hash")

    def test_stage(self):
        game = self.root / "source"
        for folder in ("data", "js", "img/tilesets"):
            (game / folder).mkdir(parents=True)
        (game / "game.rmmzproject").touch()
        (game / "js/plugins.js").write_text("var $plugins = [];")
        tiles = game / "img/tilesets/A5.png"
        Image.new("RGBA", (48, 48)).save(tiles)
        flags = [16] + [0] * 1536
        data = {
            "MapInfos": [None, dict(id=1, order=1)],
            "Tilesets": [None, dict(id=1, flags=flags, tilesetNames=[""]*4 + ["A5"])],
            "System": dict(startMapId=1, versionId=7),
            "Map001": dict(width=5, height=3, tilesetId=1, scrollType=0, events=[],
                           note="", data=[1536]*15 + [0]*75),
        }
        for name, value in data.items():
            (game / f"data/{name}.json").write_text(json.dumps(value))
        self.plan["events"] = [event("door", 1, 0)]
        self.plan["mz"] = dict(source=1, at=[2, 0], face=8, tileset=1, tile=1536)
        self.save()
        preview = self.cli("preview", "first", "source")
        stage = ("stage", "first", "source", preview["receipt"])
        self.cli(*stage, "source/bad", error="protected")
        (game / "data/Map002.json").touch()
        self.cli(*stage, "bad", error="occupied")
        (game / "data/Map002.json").unlink()
        Image.new("RGB", (48, 48)).save(tiles)
        self.cli(*stage, "bad", error="opaque")
        Image.new("RGBA", (48, 48)).save(tiles)
        (game / "notes").write_text("changed")
        self.cli(*stage, "bad", error="stale")
        (game / "notes").unlink()
        self.assertFalse((self.root / "bad").exists())
        # A late validator failure must discard even a fully written staging tree.
        data["MapInfos"][1]["parentId"] = 999
        infos = game / "data/MapInfos.json"
        original = infos.read_bytes()
        infos.write_text(json.dumps(data["MapInfos"]))
        invalid = self.cli("preview", "first", "source")
        self.cli("stage", "first", "source", invalid["receipt"], "bad", error="unresolved")
        self.assertFalse((self.root / "bad").exists())
        infos.write_bytes(original)
        self.cli(*stage, "candidate")
        self.cli(*stage, "candidate", error="exists")
        self.cli(*stage, "other")
        for path, expected in preview["changes"].items():
            for target in ("candidate", "other"):
                self.assertEqual(hashlib.sha256((self.root/target/path).read_bytes()).hexdigest(), expected)
        self.assertFalse((game / "data/Map002.json").exists())
        broken = self.root / "candidate/data/Map002.json"
        scene = json.loads(broken.read_text())
        transfer = scene["events"][1]["pages"][0]["list"][0]
        self.assertEqual(transfer["parameters"][1:5], preview["back"])
        transfer["parameters"][1] = 999
        broken.write_text(json.dumps(scene))
        validator = ROOT / "distribution/.agents/skills/validate-mz-project/scripts/validate.py"
        for project, code in (("candidate", 1), ("other", 0)):
            result = subprocess.run([sys.executable, validator, self.root/project, "--summary"],
                                    capture_output=True, text=True)
            self.assertEqual(result.returncode, code)
            self.assertEqual(bool(json.loads(result.stdout)["unresolved"]), bool(code))
