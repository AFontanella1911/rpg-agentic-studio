"""Generate an original four-pose lantern courier fixture for 006 on demand."""
import sys
from pathlib import Path
from PIL import Image, ImageDraw


def courier():
    sheet = Image.new("RGBA", (96, 96))
    for row in range(4):
        for i, stride in enumerate((-1, 0, 1, 0)):
            tile = Image.new("RGBA", (24, 24))
            d = ImageDraw.Draw(tile)
            def rect(x, y, w, h, color):
                d.rectangle((x, y, x+w-1, y+h-1), fill="#"+color)
            ink = "232038"
            for j, x in enumerate((8, 13)):
                rect(x, 17, 3, 5 if stride != (1,-1)[j] else 4, ink)
                rect(x, 19, 2, 1, "b67c52")
            rect(6, 12, 12, 7, ink)
            rect(7, 13, 10, 5, "16707c")
            rect(8, 14, 4, 3, "39b8af")
            rect(7, 12, 10, 2, "f29b43")
            rect(5, 5, 14, 8, ink)
            rect(6, 4, 12, 5, ink)
            if row != 3:
                rect(6, 8, 8 if row else 12, 4, "ffce90")
                rect(8, 9, 1, 2, ink)
                if row == 0:
                    rect(15, 9, 1, 2, ink)
            y = 2 if stride else 1
            rect(8, y, 8, 6, ink)
            rect(7, y+1, 10, 6, "b34548")
            rect(8, y+1, 7, 4, "ee6844")
            rect(9, y+1, 4, 1, "ffb960")
            rect(4, 6, 16, 2, ink)
            rect(5, 6, 14, 1, "ff943c")
            rect(4, 14+stride, 4, 5, ink)
            rect(5, 15+stride, 2, 3, "ffcc54")
            rect(5, 16+stride, 2, 1, "ffffbd")
            if row == 2:
                tile = tile.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
            sheet.paste(tile, (24*i, 24*row))
    return sheet


if __name__ == "__main__":
    with Path(sys.argv[1]).open("xb") as f:
        courier().save(f, "PNG")
