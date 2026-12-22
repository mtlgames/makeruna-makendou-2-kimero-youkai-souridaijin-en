"""Packed 4bpp tiles (unpacker $00:8788, called through JSL $00:8033; docs/re/graphics.md).

Per tile: 4 bytes = the 8 pixels of row 0 (low nibble first), then for each of rows 1-7 a mask byte and one nibble (low
first, padded to a byte) for every set bit; bit 0 = left pixel. A clear bit repeats the pixel of row 0."""


def unpack(data, pos, count):
    """(planar SNES 4bpp bytes, file offset past the block)."""
    out = bytearray()
    for _ in range(count):
        top = [data[pos + i // 2] >> 4 * (i % 2) & 15 for i in range(8)]
        pos += 4
        rows = [top]
        for _ in range(7):
            mask, row, k = data[pos], list(top), 0
            pos += 1
            for x in range(8):
                if mask >> x & 1:
                    row[x] = data[pos + k // 2] >> 4 * (k % 2) & 15
                    k += 1
            pos += (k + 1) // 2
            rows.append(row)
        out += planar(rows)
    return bytes(out), pos


def planar(rows):
    planes = [[sum((c >> p & 1) << 7 - x for x, c in enumerate(row)) for row in rows] for p in range(4)]
    return bytes(b for lo, hi in ((0, 1), (2, 3)) for y in range(8) for b in (planes[lo][y], planes[hi][y]))


def pixels(tile):
    return [[sum((tile[16 * (p >> 1) + 2 * y + (p & 1)] >> 7 - x & 1) << p for p in range(4)) for x in range(8)]
            for y in range(8)]


def pack(tiles):
    out = bytearray()
    for at in range(0, len(tiles), 32):
        top, *rows = pixels(tiles[at:at + 32])
        out += bytes(top[i] | top[i + 1] << 4 for i in range(0, 8, 2))
        for row in rows:
            rest = [c for c, t in zip(row, top) if c != t]
            out.append(sum(1 << x for x in range(8) if row[x] != top[x]))
            rest += [0] * (len(rest) % 2)
            out += bytes(rest[i] | rest[i + 1] << 4 for i in range(0, len(rest), 2))
    return bytes(out)
