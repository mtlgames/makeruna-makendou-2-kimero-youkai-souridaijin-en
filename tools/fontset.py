"""Labelled sheet of a BG3 font set as VRAM holds it: fontset.py SET OUT.png (hex set, table $00:98A9; docs/re/text.md)."""
import sys

from PIL import Image, ImageDraw

from msgtext import rom


def pieces(data, fset):
    """[(byte count, first tile, file offset)] of one font set."""
    def w(a):
        return data[a] | data[a + 1] << 8
    at, bank, out = w(0x18A9 + fset) - 0x8000, data[0x17F9 + fset] & 0x7F, []
    while w(at):
        out.append((w(at), w(at + 2) // 8, bank * 0x8000 + (w(at + 4) & 0x7FFF)))
        at += 6
    return out


if __name__ == "__main__":
    R, fset, Z = rom(), int(sys.argv[1], 16), 3
    tiles = {}
    for size, first, src in pieces(R, fset):
        print(f"tiles {first:03X}-{first + size // 16 - 1:03X} from file {src:06X}")
        for i in range(size // 16):
            tiles[first + i] = R[src + 16 * i:src + 16 * i + 16]
    rows = max(tiles) // 32 + 1
    im = Image.new("RGB", (30 + 32 * 9 * Z, rows * 9 * Z + 12), (60, 0, 60))
    d = ImageDraw.Draw(im)
    for c in range(32):
        d.text((30 + c * 9 * Z + 4, 0), f"{c:02X}", fill=(255, 220, 0))
    for r in range(rows):
        d.text((2, 14 + r * 9 * Z), f"{r * 32:03X}", fill=(255, 220, 0))
    for t, raw in tiles.items():
        for y in range(8):
            for x in range(8):
                v = (raw[2 * y] >> 7 - x & 1) | (raw[2 * y + 1] >> 7 - x & 1) << 1
                px, py = 30 + (t % 32 * 9 + x) * Z, 12 + (t // 32 * 9 + y) * Z
                im.paste([(0, 0, 0), (255, 255, 255), (90, 90, 90), (170, 170, 255)][v], (px, py, px + Z, py + Z))
    im.save(sys.argv[2])
