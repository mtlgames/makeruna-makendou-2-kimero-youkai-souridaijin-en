"""Packed 4bpp tiles (unpacker $00:8788, called through JSL $00:8033; docs/re/graphics.md).

Per tile: 4 bytes = the 8 pixels of row 0 (low nibble first), then for each of rows 1-7 a mask byte and one nibble (low
first, padded to a byte) for every set bit; bit 0 = left pixel. A clear bit repeats the pixel of row 0."""
# lookup tables: a plane byte as 8 nibbles, left pixel lowest; pixel x of colour c as its bits in the 4 plane bytes
NIBBLES = [sum((b >> 7 - x & 1) << 4 * x for x in range(8)) for b in range(256)]
PLANES = [[sum((c >> p & 1) << 8 * p + 7 - x for p in range(4)) for c in range(16)] for x in range(8)]


def block_end(data, pos, count):
    """The file offset past a block, without unpacking it."""
    for _ in range(count):
        pos += 4
        for _ in range(7):
            pos += 1 + (data[pos].bit_count() + 1) // 2
    return pos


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
    lines = [sum(PLANES[x][c] for x, c in enumerate(row)).to_bytes(4, "little") for row in rows]
    return b"".join(ln[:2] for ln in lines) + b"".join(ln[2:] for ln in lines)


def pixels(tile):
    lines = [sum(NIBBLES[tile[at]] << p for p, at in enumerate((2 * y, 2 * y + 1, 2 * y + 16, 2 * y + 17))) for y in range(8)]
    return [[ln >> 4 * x & 15 for x in range(8)] for ln in lines]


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
