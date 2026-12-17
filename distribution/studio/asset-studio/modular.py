"""Compose three registered walking layers without changing catalog entries."""
import base64
import hashlib
import io
import json
import re
from PIL import Image, PngImagePlugin
from studio import process, safe

SLOTS = ("base", "outfit", "hair")
DIRECTIONS = ("Down", "Left", "Right", "Up")


def compose(lib, req):
    name = req.get("name", "")
    if not re.fullmatch(r"[A-Za-z0-9_-]{1,48}", name):
        raise ValueError("Use 1–48 letters A–Z, numbers, underscores or hyphens.")
    export = req.get("export") is True
    sheet = None
    feet, warnings, sources, pending = [], [], {}, []
    for slot in SLOTS:
        key = req.get(slot)
        if not key and slot != "base":
            continue
        if not isinstance(key, str) or key not in lib.items:
            raise ValueError("Choose a valid " + slot)
        item = lib.items[key]
        layer, notes = process(lib.data(key), item["settings"])
        if layer.width % 3 or layer.height % 4:
            raise ValueError(slot + " needs a 3 × 4 walking grid")
        if sheet is None:
            sheet = Image.new("RGBA", layer.size)
            w, h = layer.width//3, layer.height//4
        if layer.size != sheet.size:
            raise ValueError(slot + " must use the base frame size")
        warnings.extend(slot + " · " + note for note in notes)
        if not (item.get("cleared") is True and item.get("source", "").strip()
                and item.get("terms", "").strip()):
            pending.append(slot + " needs source and rights")
        if (notes or item["settings"].get("walk") or item["settings"].get("grid")) and item.get("reviewed") is not True:
            pending.append(slot + " needs library motion review")
        sources[slot] = dict(id=key, settings=item["settings"], source=item.get("source"),
                             terms=item.get("terms"), name=item["name"])
        alpha = layer.getchannel("A")
        for i in range(12):
            x, y = i%3*w, i//3*h
            mask = alpha.crop((x, y, x+w, y+h))
            box = mask.getbbox()
            label = f"{slot} · {DIRECTIONS[i//3]} {i%3+1}"
            if not box or mask.getextrema()[0] != 0:
                raise ValueError(label + " needs visible pixels and transparency")
            if 0 in box[:2] or box[2] == w or box[3] == h:
                warnings.append(label + " touches an edge")
            if slot == "base":
                feet.append(box[3])
            elif box[3] > feet[i]:
                warnings.append(label + " extends below the base")
        sheet.alpha_composite(layer)
    if len(set(feet)) > 1:
        warnings.append("Foot baseline varies across base frames")
    recipe = json.dumps(dict(version=1, name=name, layers=sources, cell=[w,h]),
                        sort_keys=True, separators=(",", ":"))
    digest = hashlib.sha256(recipe.encode())
    digest.update(sheet.tobytes())
    revision = digest.hexdigest()
    filename = f"${name}-{revision[:12]}.png"
    info = PngImagePlugin.PngInfo()
    info.add_itxt("studio.recipe", recipe, zip=True)
    stream = io.BytesIO()
    sheet.save(stream, "PNG", pnginfo=info)
    if export:
        if pending:
            raise ValueError(". ".join(pending))
        if req.get("reviewed") is not True or req.get("revision") != revision:
            raise ValueError("Preview changed or unreviewed. Review again.")
        dest = safe(safe(lib.root / "processed") / filename)
        with dest.open("xb") as output:
            output.write(stream.getvalue())
        return dict(file=filename, revision=revision)
    return dict(png=base64.b64encode(stream.getvalue()).decode(), cell=[w,h],
                revision=revision, warnings=warnings, pending=pending, feet=feet,
                recipe=json.loads(recipe), file=filename)
