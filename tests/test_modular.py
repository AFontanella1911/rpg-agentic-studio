import io
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "distribution/studio/asset-studio"))
try:
    from PIL import Image
except ImportError:
    raise unittest.SkipTest("Use the existing Asset Studio environment")
from studio import Library
from modular import compose


class Modular(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.lib = Library(Path(tmp.name) / "art")
        self.req = dict(name="Hero", base=self.layer("base", 6),
                        outfit=self.layer("outfit", 4), hair=self.layer("hair", 2))

    def layer(self, name, y, width=8, skip=-1, color=70):
        im = Image.new("RGBA", (width*3, 32))
        for i in range(12):
            if i != skip:
                im.putpixel((i%3*width+4, i//3*8+y), (color, i, 20, 255))
        out = io.BytesIO()
        im.save(out, "PNG")
        key = self.lib.add(name, out.getvalue())
        self.lib.save(key, dict(source="fixture", terms="test", cleared=True))
        return key

    def preview(self):
        return compose(self.lib, self.req)

    def approve(self):
        self.req.update(reviewed=True, revision=self.preview()["revision"], export=True)

    def test_ac1_ac4(self):
        for name in ["Hero", "Guard"]:
            self.req.update(name=name, hair=self.layer(name+"hair", 2, color=20),
                            outfit=self.layer(name+"coat", 4, color=30))
            self.approve()
            result = self.preview()
            with Image.open(self.lib.root / "processed" / result["file"]) as im:
                self.assertEqual(im.size, (24, 32))
                for i in range(12):
                    for y, red in [(2, 20), (4, 30), (6, 70)]:
                        self.assertEqual(im.getpixel((i%3*8+4, i//3*8+y)), (red, i, 20, 255))
                    self.assertEqual(im.getpixel((i%3*8, i//3*8))[3], 0)
            with self.assertRaises(FileExistsError):
                self.preview()
            self.req.pop("export")

    def test_ac2(self):
        for key in [self.layer("wrong", 4, 9), self.layer("empty", 2, skip=8)]:
            self.req["hair"] = key
            with self.assertRaises(ValueError):
                self.preview()
        self.req["hair"] = self.layer("low", 7)
        self.assertIn("below", str(self.preview()["warnings"]))

    def test_ac3_ac4(self):
        self.approve()
        self.req["hair"] = self.layer("new", 2)
        with self.assertRaises(ValueError):
            self.preview()
        self.req.pop("export")
        self.approve()
        self.req["reviewed"] = False
        with self.assertRaises(ValueError):
            self.preview()
        self.req["reviewed"] = True
        self.lib.save(self.req["base"], dict(cleared=False))
        with self.assertRaises(ValueError):
            self.preview()
        self.assertFalse(list((self.lib.root/"processed").iterdir()))

    def test_ac4_paths(self):
        self.req["name"] = "../bad"
        with self.assertRaises(ValueError):
            self.preview()
        self.req["name"] = "Valid"
        self.approve()
        dest = self.lib.root/"processed"
        dest.rmdir()
        dest.symlink_to(self.lib.root/"inbox")
        with self.assertRaises(ValueError):
            self.preview()

    def test_ac2_opaque_and_drift(self):
        im = Image.new("RGBA", (24, 32), "white")
        output = io.BytesIO()
        im.save(output, "PNG")
        self.req["base"] = self.lib.add("opaque", output.getvalue())
        with self.assertRaisesRegex(ValueError, "transparency"):
            self.preview()
        self.req["base"] = self.layer("newbody", 5)
        self.lib.save(self.req["base"], dict(settings={"pixels": [[3, 6, "#ffffff"]]}))
        self.assertIn("Foot baseline varies", str(self.preview()["warnings"]))

    def test_ac1_order_and_optional_layers(self):
        self.req.update(outfit=self.layer("cloth", 4, color=100),
                        hair=self.layer("bangs", 4, color=140))
        import base64
        for expected, remove in [(140, None), (100, "hair"), (0, "outfit")]:
            if remove:
                self.req.pop(remove)
            with Image.open(io.BytesIO(base64.b64decode(self.preview()["png"]))) as im:
                self.assertEqual(im.getpixel((4, 4))[0], expected)

    def test_ac5_package(self):
        import runpy
        root = Path(__file__).resolve().parents[1]
        package = runpy.run_path(str(root / "tools/bootstrap.py"))
        additions = set(package["CHARACTER_FILES"])
        self.assertTrue(additions.isdisjoint(package["GODOT_PACKAGE"]))
        self.assertEqual(package["LAYOUTS"][-1] - additions, package["LAYOUTS"][-2])
        for name in additions:
            self.assertTrue((root/package["PACKAGE"][name]).is_file())

    def test_ac3_local_server(self):
        import http.client
        import json
        import subprocess
        from urllib.parse import urlsplit
        root = self.lib.root.parent
        (root / "game.rmmzproject").touch()
        path = Path(__file__).resolve().parents[1]/"distribution/studio/asset-studio/studio.py"
        with subprocess.Popen([sys.executable, path, "serve", "--project", root, "--port", "0"],
                              stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True) as server:
            try:
                url = server.stdout.readline().strip()
                address = urlsplit(url)
                def call(endpoint, req=None, origin=url):
                    conn = http.client.HTTPConnection(address.hostname, address.port, timeout=5)
                    try:
                        conn.request("GET" if req is None else "POST", endpoint,
                                     None if req is None else json.dumps(req), {"Origin": origin})
                        response = conn.getresponse()
                        return response.status, response.read()
                    finally:
                        conn.close()
                for endpoint in ["/", "/characters", "/characters.js"]:
                    self.assertEqual(call(endpoint)[0], 200)
                self.assertEqual(call("/compose", self.req, "https://example.org")[0], 403)
                status, raw = call("/compose", self.req)
                self.assertEqual(status, 200)
                preview = json.loads(raw)
                self.assertEqual(preview["revision"], self.preview()["revision"])
                status, raw = call("/compose", dict(self.req, export=True, reviewed=True,
                                                      revision=preview["revision"]))
                self.assertEqual(status, 200)
                with Image.open(self.lib.root/"processed"/json.loads(raw)["file"]) as result:
                    self.assertEqual(json.loads(result.info["studio.recipe"]), preview["recipe"])
            finally:
                server.terminate()
