"""Local asset library and reproducible PNG export."""
import argparse
import sys
import copy
import hashlib
import io
import json
import re
from pathlib import Path
from PIL import Image, ImageOps, ImageChops, ImageDraw, ImageColor

HOME = Path(__file__).resolve().parent
LIMIT = 32 * 1024 * 1024
CATEGORIES = "Characters Creatures Weapons Armor Items Icons Portraits Environments Tilesets Backgrounds Effects UI References Uncategorized".split()


def check_size(w, h):
    if min(w, h) < 1 or max(w, h) > 16384 or w*h > 16000000:
        raise ValueError("Invalid size or over 16 megapixels")


def read(data, frame=0):
    with Image.open(io.BytesIO(data), formats=["PNG", "JPEG", "GIF", "WEBP"]) as im:
        check_size(*im.size)
        count = getattr(im, "n_frames", 1)
        if count > 512:
            raise ValueError("Over 512 frames")
        im.seek(frame)
        return ImageOps.exif_transpose(im).convert("RGBA"), count, im.format, im.info.get("duration", 100)


def suggest(im, name):
    w, h = im.size
    alpha = im.getchannel("A").getextrema()[0] == 0
    single = Path(name).name.startswith(("$", "!$"))
    result = dict(layout="review", reason=f"{w} × {h} · check layout")
    for layout, cols, rows in [("eight",12,8), ("single",3,4)]:
        size = w // cols
        if w != cols*size or h != rows*size or size < 8:
            continue
        if not alpha or (single and layout == "eight"):
            return result
        label = "single" if single else "transparent"
        return dict(layout=layout, cell=size, reason=f"{cols} × {rows} grid · {size}px · {label}")
    return result


def color_mask(im, color, tolerance):
    if not re.fullmatch("#[0-9a-fA-F]{6}", color):
        raise ValueError("Use #RRGGBB")
    mask = Image.new("L", im.size, 255)
    for band, channel in zip(im.split(), ImageColor.getrgb(color)):
        mask = ImageChops.multiply(mask, band.point(
            lambda v: 255 if abs(v-channel) <= tolerance else 0))
    return mask


def process(data, settings):
    im, count, _, _ = read(data)
    if count > 1:
        raise ValueError("Animated source: preview only")
    if settings.get("crop"):
        x, y, w, h = settings["crop"]
        if min(x, y) < 0 or min(w, h) < 1 or x+w > im.width or y+h > im.height:
            raise ValueError("Crop outside source")
        im = im.crop((x, y, x+w, y+h))
    color = settings.get("key")
    if color:
        tolerance = settings.get("tolerance",0) if settings.get("edge") else 0
        if not isinstance(tolerance,int) or not 0 <= tolerance <= 255:
            raise ValueError("Tolerance must be 0–255")
        mask = color_mask(im, color, tolerance)
        if settings.get("edge"):
            background = im.getchannel("A").point(lambda a: 255 if not a else 0)
            border = ImageOps.expand(ImageChops.lighter(mask, background), 1, fill=255)
            ImageDraw.floodfill(border, (0,0), 127)
            mask = ImageOps.crop(border, 1).point(lambda v: 255 if v == 127 else 0)
        im.paste((0, 0, 0, 0), mask=mask)
    for old, new in settings.get("swaps", []):
        alpha = im.getchannel("A")
        im.paste(ImageColor.getrgb(new)+(255,), mask=color_mask(im, old, 0))
        im.putalpha(alpha)
    scale, pad = settings.get("scale", 1), settings.get("pad", 0)
    if type(scale) != int or type(pad) != int or not 1 <= scale <= 16 or not 0 <= pad <= 1024:
        raise ValueError("Use integer scale 1–16 and padding 0–1024")
    walk = settings.get("walk")
    cols, rows = (3, 4) if walk else (1, 1)
    w, h = settings["cell"] if walk else im.size
    grid = settings.get("grid")
    if grid is not None:
        if walk or not isinstance(grid, list) or len(grid) != 2 or any(
                type(n) != int or n < 1 for n in grid) or grid[0]*grid[1] > 4096:
            raise ValueError("Expected 1–4096 frames")
        cols, rows = grid
        w, h = settings["cell"]
        if type(w) != int or type(h) != int or (w*cols, h*rows) != im.size:
            raise ValueError("Frame dimensions and grid must match the cropped sheet")
    check_size(w, h)
    if im.width % w or im.height % h:
        raise ValueError("Grid must fit cropped image exactly")
    xs, ys = (settings["poses"], settings["rows"]) if walk else (range(cols), range(rows))
    for seq, n, bound in [(xs, cols, im.width//w), (ys, rows, im.height//h)]:
        if len(seq) != n or len(set(seq)) != n or any(type(i) != int or not 0 <= i < bound for i in seq):
            raise ValueError("Select distinct poses and directions inside grid")
    fw, fh = w*scale+pad*2, h*scale+pad*2
    check_size(fw*cols, fh*rows)
    out = Image.new("RGBA", (fw*cols, fh*rows))
    warnings, feet = set(), set()
    for row, y in enumerate(ys):
        for col, x in enumerate(xs):
            part = im.crop((x*w, y*h, (x+1)*w, (y+1)*h))
            for px, py, value in settings.get("pixels", []):
                if not 0 <= px < w*cols or not 0 <= py < h*rows:
                    raise ValueError("Correction outside current layout")
                if px//w == col and py//h == row:
                    part.putpixel((px%w, py%h), ImageColor.getcolor(value, "RGBA") if value else (0,0,0,0))
            if walk:
                box = part.getchannel("A").getbbox()
                if not box:
                    raise ValueError(f"Empty pose at {x+1}, {y+1}")
                if part.getchannel("A").getextrema()[0] != 0:
                    raise ValueError("Transparent background required")
                feet.add(box[3])
                if min(box[:2]) == 0 or box[2] == w or box[3] == h:
                    warnings.add("Pixels touch a frame edge")
            out.paste(part.resize((w*scale, h*scale), Image.Resampling.NEAREST),
                      (col*fw+pad, row*fh+pad))
    if len(feet) > 1:
        warnings.add("Foot baseline varies")
    return out, sorted(warnings)


def safe(path):
    if path.is_symlink():
        raise ValueError(f"Linked path refused: {path.name}")
    return path


class Library:
    def __init__(self, root):
        self._root = safe(root)
        for folder in ("inbox", "originals", "processed"):
            safe(root / folder).mkdir(parents=True, exist_ok=True)
        self.file = safe(root / "catalog.json")
        self.items = json.loads(self.file.read_text()) if self.file.exists() else {}
        for key, item in self.items.items():
            if not item.get("error") and "hint" not in item:
                item["hint"] = suggest(read(self.data(key))[0], item["name"])

    @property
    def root(self):
        return safe(self._root)

    def commit(self):
        tmp = safe(self.root / ".catalog.tmp")
        with tmp.open("x") as f:
            json.dump(self.items, f, indent=2)
        tmp.replace(self.file)

    def add(self, name, data, error=None):
        if not name or "\0" in name or Path(name).is_absolute() or ".." in Path(name).parts or "\\" in name:
            raise ValueError("Invalid relative path")
        key = hashlib.sha256(name.encode()+b"\0"+data).hexdigest()
        if key in self.items:
            return key
        meta = dict(name=name, category="Uncategorized", settings={}, cleared=False)
        if error:
            meta["error"] = error
        else:
            try:
                im, frames, fmt, _ = read(data)
                meta.update(hint=suggest(im, name), width=im.width, height=im.height, frames=frames, format=fmt)
            except Exception:
                meta["error"] = "Unreadable or unsupported image"
            dest = safe(safe(self.root / "originals") / key)
            if not dest.exists():
                with dest.open("xb") as f:
                    f.write(data)
        self.items[key] = meta
        self.commit()
        return key

    def scan(self):
        base = safe(self.root / "inbox")
        for path in sorted(base.rglob("*")):
            if path.is_symlink() or not path.is_file():
                continue
            name = path.relative_to(base).as_posix()
            try:
                if path.stat().st_size > LIMIT:
                    self.add(name, b"", "Above 32 MiB")
                else:
                    self.add(name, path.read_bytes())
            except OSError as exc:
                self.add(name, b"", exc.strerror)

    def data(self, key):
        if not re.fullmatch("[a-f0-9]{64}", key) or key not in self.items:
            raise ValueError("Unknown asset")
        data = safe(safe(self.root / "originals") / key).read_bytes()
        if hashlib.sha256(self.items[key]["name"].encode()+b"\0"+data).hexdigest() != key:
            raise ValueError("Original changed")
        return data

    def save(self, key, values):
        item = self.items[key]
        if "settings" in values and not isinstance(values["settings"], dict):
            raise ValueError("Invalid settings")
        if any(not isinstance(values.get(f, ""), str) for f in ("source", "terms")):
            raise ValueError("Invalid metadata")
        if values.get("category", item["category"]) not in CATEGORIES:
            raise ValueError("Unknown category")
        if "settings" in values and values["settings"] != item["settings"]:
            item["reviewed"] = False
        for field in ("settings", "category", "source", "terms", "cleared", "reviewed", "purpose"):
            if field in values:
                item[field] = values[field]
        self.commit()

    def transfer(self, source, keys, persist=True):
        src = self.items[source]
        skipped = []
        for k in keys:
            m = self.items[k]
            if k == source:
                continue
            if (src.get("frames") != 1 or m.get("frames") != 1 or
                    (src["width"],src["height"]) != (m["width"],m["height"])):
                skipped.append(k)
                continue
            settings = copy.deepcopy(src["settings"])
            settings.pop("pixels", None)
            if m["settings"].get("pixels"):
                skipped.append(k)
                continue
            if settings != m["settings"]:
                m.update(settings=settings, reviewed=False)
        if persist:
            self.commit()
        return skipped

    def batch(self, keys, export=False, skipped=()):
        report = []
        for key in keys:
            try:
                m = self.items[key]
                if key in skipped:
                    raise ValueError("Incompatible preset or local corrections")
                if m.get("error"):
                    raise OSError(m["error"])
                s = m["settings"]
                im, notes = process(self.data(key), s)
                if not im.getchannel("A").getbbox():
                    raise ValueError("Empty result")
                if not (m.get("cleared") is True and m.get("source","").strip() and m.get("terms","").strip()):
                    raise ValueError("Confirm source and rights")
                if (notes or s.get("walk") or s.get("grid")) and m.get("reviewed") is not True:
                    raise ValueError("Review motion and edges. " + ", ".join(notes))
                stem = re.sub("[^A-Za-z0-9_-]", "_", Path(m["name"]).stem)[:64]
                filename = ("$" if s.get("walk") else "") + stem + "-" + key[:10] + ".png"
                dest = safe(safe(self.root / "processed") / filename)
                if dest.exists():
                    raise ValueError("Output exists: " + filename)
                if export:
                    with dest.open("xb") as f:
                        im.save(f, "PNG")
                status, reason = "ready", filename
            except (ValueError, KeyError, TypeError) as exc:
                status, reason = "review", str(exc)
            except Exception as exc:
                status, reason = "failed", str(exc)
            row = dict(id=key, status=status, reason=reason)
            if status == "ready":
                row.update(source=m["source"], terms=m["terms"], purpose=m.get("purpose",""),
                           destination="img/characters/"+filename if s.get("walk") else "Choose destination")
            report.append(row)
        return report


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["serve", "scan", "preview", "export"])
    parser.add_argument("--project", type=Path, default=Path.cwd())
    parser.add_argument("--port", type=int, default=8765)
    parser.add_argument("--ids", nargs="+")
    parser.add_argument("--preset", help="Use this ID’s settings for this invocation only")
    args = parser.parse_args()
    root = args.project.resolve(strict=True)
    godot = (root / "project.godot").is_file()
    if godot == (root / "game.rmmzproject").is_file():
        parser.error("Choose one supported project root")
    # Hold the directory lock for this process, including the browser session.
    if sys.platform == "darwin" or sys.platform.startswith("linux"):
        import fcntl
        import os
        fd = os.open(root, os.O_RDONLY)
        try:
            fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            parser.error("Asset Studio already has this project open")
    library = Library(root / (".studio-art" if godot else "art"))
    if args.action == "serve":
        from server import serve
        serve(library, args.port)
    elif args.action == "scan":
        library.scan()
        print(json.dumps(library.items, indent=2))
    else:
        ids = args.ids or list(library.items)
        if any(k not in library.items for k in ids) or (args.preset and args.preset not in library.items):
            parser.error("Unknown ID. Use scan to list the library.")
        skipped = library.transfer(args.preset, ids, False) if args.preset else []
        results = library.batch(ids, args.action == "export", skipped)
        print(json.dumps(results, indent=2))
        raise SystemExit(int(any(r["status"] != "ready" for r in results)))
