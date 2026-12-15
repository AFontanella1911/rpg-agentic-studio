import io
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "distribution/studio/asset-studio"))
try:
    from PIL import Image
except ImportError:
    raise unittest.SkipTest("Run with the isolated asset studio environment")
from studio import Library, process


def png(image):
    buf = io.BytesIO()
    image.save(buf, format="PNG")
    return buf.getvalue()


class Assets(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name) / "art"
        self.lib = Library(self.root)
        self.data = png(Image.new("RGB", (4, 3), "red"))

    def test_scan(self):
        inbox = self.root / "inbox"
        (inbox / "nested").mkdir()
        (inbox / "nested/a.png").write_bytes(self.data)
        (inbox / "a.png").write_bytes(self.data)
        (inbox / "bad.png").write_bytes(b"bad")
        (inbox / "link").symlink_to(self.root.parent)
        self.lib.scan()
        self.lib.scan()
        self.lib.add("nested/a.png", self.data)
        self.assertEqual(len(self.lib.items), 3)
        self.assertEqual(sum(bool(x.get("error")) for x in self.lib.items.values()), 1)
        with self.assertRaises(ValueError):
            self.lib.add("../escape", self.data)
        self.assertEqual((inbox / "a.png").read_bytes(), self.data)

    def test_export(self):
        key = self.lib.add("a.png", self.data)
        self.assertEqual(self.lib.batch([key], True)[0]["status"], "review")
        settings = dict(crop=[1, 0, 2, 3], scale=2, pad=1, key="#00ff00")
        self.lib.save(key, dict(category="Items", source="Test", terms="Own", cleared=True,
                                settings=settings))
        lib = Library(self.root)
        self.assertEqual(lib.items[key]["category"], "Items")
        self.assertEqual(lib.batch([key], True)[0]["status"], "ready")
        self.assertEqual(lib.batch([key], True)[0]["status"], "review")
        with Image.open(next((self.root / "processed").glob("*.png"))) as out:
            self.assertEqual(out.size, (6, 8))
            self.assertEqual(out.getpixel((1, 1)), (255, 0, 0, 255))
            self.assertEqual(out.getpixel((0, 0))[3], 0)
        self.assertEqual(process(self.data, {"key":"#ff0000"})[0].getbbox(), None)

    def test_walk(self):
        img = Image.new("RGBA", (32, 32))
        for i in range(16):
            img.putpixel((8*(i%4)+3, 8*(i//4)+6), (i, 0, 0, 255))
        s = dict(walk=True, cell=[8, 8], rows=[3, 2, 1, 0], poses=[2, 1, 0])
        out, warnings = process(png(img), s)
        self.assertFalse(warnings)
        self.assertEqual(out.size, (24, 32))
        self.assertEqual(out.getpixel((3, 6))[0], 14)
        with self.assertRaises(ValueError):
            process(png(img), dict(s, poses=[0, 1, 4]))
        img.putpixel((3, 6), (0, 0, 0, 0))
        with self.assertRaises(ValueError):
            process(png(img), s)
        img.putpixel((3, 7), (0, 0, 0, 255))
        self.assertEqual(len(process(png(img), s)[1]), 2)

    def test_batch_and_protected_paths(self):
        image = Image.new("RGB", (4, 4), "red")
        gif = io.BytesIO()
        image.save(gif, "GIF", save_all=True, append_images=[Image.new("RGB", (4, 4), "blue")])
        ids = [self.lib.add(name, data) for name, data in
               [("still.png", self.data), ("loop.gif", gif.getvalue()), ("oops", b"broken")]]
        for k in ids:
            self.lib.save(k, dict(cleared=True, source="Fixture", terms="Own"))
        self.assertEqual(self.lib.items[ids[1]]["frames"], 2)
        report = self.lib.batch(ids)
        self.assertEqual([x["status"] for x in report], ["ready", "review", "failed"])
        processed = self.root / "processed"
        self.assertFalse(list(processed.iterdir()))
        processed.rmdir()
        processed.symlink_to(self.root.parent)
        self.assertEqual(self.lib.batch(ids[:1], True)[0]["status"], "review")
        self.assertFalse(list(self.root.parent.glob("*.png")))

    def test_color_and_padding(self):
        im = Image.new("RGBA", (2,1), (12,34,56,255))
        im.putpixel((1,0), (12,34,57,125))
        out,_ = process(png(im), dict(key="#0c2238", scale=2, pad=2))
        self.assertEqual(out.size, (8,6))
        self.assertEqual(out.getpixel((3,2))[3], 0)
        self.assertEqual(out.getpixel((4,2)), (12,34,57,125))
        with self.assertRaises(ValueError):
            process(png(im), dict(crop=[0,0,3,1]))

    def test_loopback(self):
        import subprocess
        import http.client
        from urllib.parse import urlsplit
        root = self.root.parent
        (root / "game.rmmzproject").touch()
        with subprocess.Popen([sys.executable, Path(sys.path[0]) / "studio.py", "serve",
                               "--project", root, "--port", "0"],
                              stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True) as server:
            try:
                url = server.stdout.readline().strip()
                address = urlsplit(url)
                self.assertEqual(address.hostname, "127.0.0.1")
                for path, origin, status in [("/list", url, 200), ("/scan", "http://example.org", 403),
                                             ("/upload", url, 400)]:
                    conn = http.client.HTTPConnection(address.hostname, address.port, timeout=5)
                    conn.request("POST", path, b"{}", {"Origin": origin, "X-Name": "../escape"})
                    response = conn.getresponse()
                    response.read()
                    conn.close()
                    self.assertEqual(response.status, status)
            finally:
                server.terminate()

    def test_suggest(self):
        from studio import suggest
        for size, name, layout in [((144,192), "$A.png", "single"),
                                   ((576,384), "People.png", "eight"),
                                   ((96,96), "art.png", "review")]:
            im = Image.new("RGBA", size)
            im.putpixel((2,2), (255,0,0,255))
            self.assertEqual(suggest(im, name)["layout"], layout)

    def test_touchup(self):
        im = Image.new("RGB", (5,5), "white")
        for x,y in [(1,2),(2,1),(3,2),(2,3)]:
            im.putpixel((x,y),(0,0,0))
        im.putpixel((0,0),(250,250,250))
        s = dict(key="#ffffff", edge=True, tolerance=6,
                 swaps=[["#000000","#ff0000"]], pixels=[[1,2,None],[3,2,"#00ff00"]])
        out,_ = process(png(im), s)
        self.assertEqual(out.getpixel((0,0))[3],0)
        self.assertEqual(out.getpixel((2,2)),(255,255,255,255))
        self.assertEqual(out.getpixel((2,1)),(255,0,0,255))
        self.assertEqual(out.getpixel((1,2))[3],0)
        self.assertEqual(out.getpixel((3,2)),(0,255,0,255))

    def test_transfer(self):
        k = self.lib.add("a.png",self.data)
        other = self.lib.add("b.png",self.data)
        self.lib.save(k,dict(settings={"scale":2,"pixels":[[0,0,None]]}))
        self.lib.save(other,dict(reviewed=True))
        self.lib.transfer(k,[other])
        self.assertEqual(self.lib.items[other]["settings"],{"scale":2})
        self.assertFalse(self.lib.items[other]["reviewed"])
