"""Take every text and packed picture out of the ROM and put it back: pack(rom, unpack(rom)) == rom (tests/test_identity.py).

build.py edits the parts in between. pack() blanks each region before it writes, so a byte it forgets shows up in the test.
Formats: docs/re/text.md, docs/re/graphics.md."""
import battletext
import msgtext
import packtiles
import scenescript
import windows
from msgtext import BANK

MESSAGES = (0x014C5D, 0x017041)  # the text pools, [start, end): end = first byte the pool may not touch
WINDOWS = (0x014198, 0x014B1F)
CALLS = (0x02806C, 0x0281EA)
STRAY = {0x2A: b"\x0e\x00"}  # two bytes nothing points to, in front of this message
UNUSED_WINDOWS = {0xC578: 140, 0xC864: 64}  # old menu lists nothing points to: drop them if the pool runs out of room
# words the menu codes 8006 (difficulty), 8007 (time), 8008 (sound) print: (file offset, count, codes in each fixed slot)
VALUES = {0x8006: (0x00765A, 4, 7), 0x8007: (0x0076E1, 4, 2), 0x8008: (0x007731, 2, 4)}
TEXT_RANGES = [MESSAGES, WINDOWS, CALLS, *((at, at + 2 * n * size) for at, n, size in VALUES.values())]
PICTURES, PICTURE_COUNT =0x02923A, 13  # [tiles: 2][address: 3] each: stages, logo, others
# versus menu plates: four pictures back to back, each with its own upload record [tiles: 2][VRAM: 2][address: 3]
PLATE_RECORDS = (0x011931, 0x011938, 0x011943, 0x01194A)
SPRITES = {0x12D800: 64, 0x166800: 156}  # raw 4bpp tiles (file offset: count) with Maririn's trash bag; fighters aren't packed


def w(data, at):
    return data[at] | data[at + 1] << 8


def words(codes):
    return b"".join(c.to_bytes(2, "little") for c in codes)


def picture_pointers(data):
    """File offsets of every [tiles: 2][address: 3] record."""
    out = [PICTURES + 5 * i for i in range(PICTURE_COUNT)]
    for scene in range(scenescript.SCENES):
        first = 0x010000 + w(data, 0x018000 + 2 * scene)
        out += [first + 8 * i for i in range(len(scenescript.blocks(data, scene)))]
    return out


def picture_at(data, record):
    return (data[record + 4] & 0x7F) << 15 | w(data, record + 2) & 0x7FFF


def picture_sizes(data):
    """{file offset: tiles} of every picture, at the address the game unpacks it from."""
    return ({picture_at(data, r): w(data, r) for r in picture_pointers(data)}
            | {picture_at(data, r + 2): w(data, r) for r in PLATE_RECORDS})


def unpack(data):
    """messages: [(text, {code: char})] by id; windows: [(tilemap offset, width, height, frame, text key)] by id;
    window_texts: {key: (header, items or None)}; calls: [(big glyphs?, codes)] by id; values: {menu code: [codes]};
    pictures: {file offset: 4bpp tiles}"""
    pages, use = msgtext.load_pages(), scenescript.usage(data)
    parts = {"messages": [], "windows": [], "window_texts": {}, "calls": [], "values": {}, "pictures": {}}
    for i, addr in enumerate(msgtext.pointers(data)):
        codes = msgtext.slot_maps(pages, use[i][1])
        parts["messages"].append((msgtext.decode(data, BANK + addr, codes)[0], codes))
    for i, pos, width, height, key, items in windows.windows(data):
        parts["windows"].append((pos, width, height, w(data, windows.TABLE + 8 * i + 4), key))
        # a message window has no items and its header stops at byte 6
        parts["window_texts"][key] = (data[BANK + key:BANK + key + (7 if items is None else 8)], items)
    for _, addr, size, _ in battletext.entries(data):
        at = battletext.BANK + addr
        parts["calls"].append((data[at] >> 7, [w(data, a) for a in range(at + 1, at + size, 2)]))
    for code, (at, count, size) in VALUES.items():
        parts["values"][code] = [[w(data, at + 2 * (i * size + k)) for k in range(size)] for i in range(count)]
    for at, tiles in picture_sizes(data).items():
        parts["pictures"][at] = packtiles.unpack(data, at, tiles)[0]
    for at, tiles in SPRITES.items():
        parts["pictures"][at] = data[at:at + 32 * tiles]
    return parts


def pack_window_text(header, items):
    out = bytearray(header)
    for item in items or []:
        length, operand = 0, False
        for code in item:
            length += not operand
            operand = not operand and code in windows.NUMBER
        out += bytes([length, 0]) + words(item)
    return bytes(out)


def fill(out, pool, blobs):
    """Write [(key, bytes)] back to back; {key: file offset}."""
    at, places = pool[0], {}
    for key, blob in blobs:
        places[key] = at
        at += len(blob)
    if at > pool[1]:
        raise ValueError(f"pool {pool[0]:06X}: {at - pool[1]} bytes too many")
    out[pool[0]:pool[1]] = b"".join(b for _, b in blobs).ljust(pool[1] - pool[0], b"\xff")
    return places


def pack(data, parts):
    """The ROM with `parts` in place of its own; text keeps the dump's order in its pool and every pointer is rewritten."""
    out, blobs = bytearray(data), []
    pools = {"messages": MESSAGES, "windows": WINDOWS, "calls": CALLS} | parts.get("pools", {})
    addrs = msgtext.pointers(data)
    same = {i: m for i, m in enumerate(parts["messages"]) if isinstance(m, int)}  # an id in place of a text: shares that message
    for i in sorted(set(range(len(addrs))) - set(same), key=addrs.__getitem__):
        if i in STRAY:
            blobs.append(("stray", STRAY[i]))
        blobs.append((i, msgtext.encode(*parts["messages"][i])))
    places = fill(out, pools["messages"], blobs)
    for i in range(len(addrs)):
        out[msgtext.TABLE + 2 * i:msgtext.TABLE + 2 * i + 2] = words([places[same.get(i, i)] - BANK])

    blobs = [(key, pack_window_text(*text)) for key, text in parts["window_texts"].items()]
    blobs += [(key, data[BANK + key:BANK + key + size]) for key, size in UNUSED_WINDOWS.items()]
    places = fill(out, pools["windows"], sorted(blobs))
    for i, (pos, width, height, frame, key) in enumerate(parts["windows"]):
        at = windows.TABLE + 8 * i
        out[at:at + 8] = words([pos]) + bytes([width, height]) + words([frame, places[key] - BANK])

    addrs = [addr for _, addr, _, _ in battletext.entries(data)]
    places = fill(out, pools["calls"], [(i, bytes([parts["calls"][i][0] << 7 | len(parts["calls"][i][1])])
                                + words(parts["calls"][i][1])) for i in sorted(range(len(addrs)), key=addrs.__getitem__)])
    for i in range(len(addrs)):
        out[battletext.TABLE + 2 * i:battletext.TABLE + 2 * i + 2] = words([places[i] - battletext.BANK])

    for code, values in parts["values"].items():
        at, count, size = VALUES[code]
        out[at:at + 2 * count * size] = b"\xff" * (2 * count * size)
        for i, value in enumerate(values):
            if len(value) > size:
                raise ValueError(f"value {code:04X}.{i}: {len(value) - size} codes too many")
            blob = words(value + [1] * (size - len(value)))  # 1 = the panel's space
            out[at + 2 * i * size:at + 2 * (i + 1) * size] = blob

    for at, tiles in parts["pictures"].items():
        if at in SPRITES:
            out[at:at + 32 * SPRITES[at]] = tiles
            continue
        end = packtiles.block_end(data, at, len(tiles) // 32)
        blob = packtiles.pack(tiles)
        # shortcut: a picture must fit its old slot; move it to free space and rewrite its records when one outgrows it
        if len(blob) > end - at:
            raise ValueError(f"picture {at:06X}: {len(blob) - (end - at)} bytes too many")
        out[at:end] = blob.ljust(end - at, b"\xff")
    return bytes(out)
