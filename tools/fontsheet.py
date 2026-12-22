"""Labelled sheet of a 16x16 2bpp font page: fontsheet.py FILE_OFFSET FIRST LAST OUT.png [PAGE] (hex cells; PAGE = section
of tbl/jp.tbl to print under each cell). Cells sit 8 per 512 bytes, lower half one 16-tile row down."""
import glob
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
rom = Path(glob.glob(str(ROOT / "rom" / "*.sfc"))[0]).read_bytes()
base, first, last = (int(a, 16) for a in sys.argv[1:4])
names = {}
if len(sys.argv) > 5:
    from msgtext import load_pages
    names = load_pages()[sys.argv[5]]
font = ImageFont.truetype("msgothic.ttc", 20) if names else None
Z, N = 3, 16
W, H = 16 * Z + 6, 16 * Z + 14 + (24 if names else 0)
im = Image.new("RGB", (N * W, ((last - first) // N + 1) * H), (30, 30, 60))
d = ImageDraw.Draw(im)
for c in range(first, last + 1):
    x0, y0 = (c - first) % N * W, (c - first) // N * H
    d.text((x0 + 2, y0), f"{c:02X}", fill=(255, 220, 0))
    if c in names:
        d.text((x0 + 12, y0 + 16 * Z + 14), names[c], font=font, fill=(120, 255, 120))
    for q in range(4):
        tile = base + c // 8 * 512 + c % 8 * 32 + (q >> 1) * 256 + (q & 1) * 16
        for y in range(8):
            p0, p1 = rom[tile + y * 2], rom[tile + y * 2 + 1]
            for x in range(8):
                v = (p0 >> 7 - x & 1) | (p1 >> 7 - x & 1) << 1
                px, py = x0 + 2 + ((q & 1) * 8 + x) * Z, y0 + 12 + ((q >> 1) * 8 + y) * Z
                im.paste([(0, 0, 0), (255, 255, 255), (90, 90, 90), (170, 170, 255)][v], (px, py, px + Z, py + Z))
im.save(sys.argv[4])
