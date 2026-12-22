"""ROM source of the BG tiles inside a screen rectangle: findtiles.py DUMP_PREFIX MAP CHR X Y W H [--big].

DUMP_PREFIX = ppudump.lua output without .vram.bin; MAP, CHR = VRAM byte addresses (hex); X Y W H = pixels in the map
(not the screen); --big for 16x16 tiles (fight stages: map F000, chr 0). Prints the file ranges, packed or raw 4bpp."""
import sys

from msgtext import rom
from packtiles import pack


def tiles(vram, mapaddr, x, y, w, h, big):
    """Tile numbers of the rectangle, flips ignored."""
    size, out = 16 if big else 8, set()
    for ty in range(y // 8, (y + h - 1) // 8 + 1):
        for tx in range(x // 8, (x + w - 1) // 8 + 1):
            cx, cy = tx * 8 // size, ty * 8 // size
            a = mapaddr + (cy % 32 * 32 + cx % 32) * 2 + (0x800 * (cx // 32) if not big else 0)
            word = vram[a] | vram[a + 1] << 8
            n = word & 0x3FF
            if big:
                n += (tx & 1 ^ (word >> 14 & 1)) + 16 * (ty & 1 ^ (word >> 15))
            out.add(n & 0x3FF)
    return sorted(out)


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if a != "--big"]
    vram, data = open(args[0] + ".vram.bin", "rb").read(), rom()
    mapaddr, chraddr = int(args[1], 16), int(args[2], 16)
    hits, lost, dups = [], [], 0
    for n in tiles(vram, mapaddr, *map(int, args[3:7]), "--big" in sys.argv):
        at = (chraddr + n * 32) & 0xFFFF
        raw = vram[at:at + 32]
        if len(set(raw)) < 3:
            continue  # flat tile
        for kind, need in (("packed", pack(raw)), ("raw", raw)):
            pos = data.find(need)
            if pos >= 0:
                hits.append((kind, pos, len(need)))
                dups += data.find(need, pos + 1) >= 0
                break
        else:
            lost.append(n)
    runs = []
    for kind, pos, size in sorted(hits):
        if runs and kind == runs[-1][0] and pos - runs[-1][2] <= 0x40:
            runs[-1][2] = pos + size
            runs[-1][3] += 1
        else:
            runs.append([kind, pos, pos + size, 1])
    print(" ".join(f"{k} {a:06X}-{b:06X}({c})" for k, a, b, c in runs), "| not found:", len(lost), "| more than once:", dups)
