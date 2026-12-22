"""Find every run of packed 4bpp tiles (packtiles.py) in the ROM and unpack it: packscan.py OUTDIR [MIN_TILES].

A run is found by its own redundancy: a stored pixel always differs from row 0 and the padding nibble is 0. Writes
OUTDIR/<file offset>.bin (planar 4bpp) and prints "start end tiles" per run."""
import os
import sys

from msgtext import rom
from packtiles import unpack


def tile_end(data, pos):
    """Offset past the packed tile at pos, or 0 when the bytes can't be one."""
    end = len(data)
    if pos + 11 > end:
        return 0
    top = [data[pos + i // 2] >> 4 * (i % 2) & 15 for i in range(8)]
    pos += 4
    for _ in range(7):
        if pos + 5 > end:
            return 0
        mask, k = data[pos], 0
        pos += 1
        for x in range(8):
            if mask >> x & 1:
                if data[pos + k // 2] >> 4 * (k % 2) & 15 == top[x]:
                    return 0
                k += 1
        if k % 2 and data[pos + k // 2] >> 4:
            return 0
        pos += (k + 1) // 2
    return pos


def runs(data, least):
    """(start, end, tiles) of the longest chains, left to right, without overlaps."""
    nexts = [tile_end(data, p) for p in range(len(data))]
    length = [0] * (len(data) + 1)
    for p in range(len(data) - 1, -1, -1):
        if nexts[p]:
            length[p] = length[nexts[p]] + 1
    p = 0
    while p < len(data):
        if length[p] >= least:
            best = max(range(p, min(p + 64, len(data))), key=length.__getitem__)
            q = best
            while nexts[q]:
                q = nexts[q]
            if len(set(data[best:q])) > 8:
                yield best, q, length[best]
            p = q
        else:
            p += 1


if __name__ == "__main__":
    ROM = rom()
    os.makedirs(sys.argv[1], exist_ok=True)
    for start, stop, count in runs(ROM, int(sys.argv[2]) if len(sys.argv) > 2 else 16):
        tiles, after = unpack(ROM, start, count)
        assert after == stop
        with open(os.path.join(sys.argv[1], f"{start:06X}.bin"), "wb") as f:
            f.write(tiles)
        print(f"{start:06X} {stop:06X} {count}")
