"""Put the English of script/ into the ROM (docs/re/text.md, "English engine"). build.py calls build().

- Messages: drawn here into one sheet of tiles per message; asm/text.asm sends the sheet to video memory when the game opens
  the box, and every message shares one list of cells that shows the sheet.
- Menus and settings: capitals of the game's own 8x8 font, in windows made wider (LAYOUT, LISTS).
- Fight calls: the same capitals at twice the height, one column a letter.

A line without English comes out as its id and filler, so build/ is a marker ROM until every line is translated."""
import re
import subprocess

import battletext
import extract
import fonts
import gfx
import msgtext
import repack
import windows
from bps import snes_checksum
from msgtext import BANK, ROOT

ASAR = ROOT / "tools" / "asar" / "asar.exe"
SIZE = 0x400000  # the dump is 2 MiB; the sheets go into the second half
# file ranges for the text: the messages leave most of their old place free; the calls move to free space in their bank
POOLS = {"messages": (0x014C5D, 0x016000), "windows": (0x016000, 0x017041), "calls": (0x02F000, 0x02F800)}
FILLER =" THE QUICK BROWN FOX JUMPS OVER THE LAZY DOG" * 9

# ---- messages
SHEETS = 0x200000  # file offset of message 00's sheet ($C0:8000 for asm/text.asm), SHEET bytes for each id
SHEET, COLUMNS, ROWS, FIRST = 0x1000, 12, 5, 64  # 60 cells of 16x16 pixels, shown from glyph 64 (tile 100) up
MARGIN = 2  # blank pixels at both ends of a line
LINE = COLUMNS * 16 - 2 * MARGIN
STAFF = range(0x88, 0x96)  # Latin 8x8 text already
BLANK = (0x00, 0x84)  # these only clear the box

# ---- menus: {window: (row, column, width, height)}, columns and sizes without the frame.
# The two players' lists are open side by side: player 1 has columns 1-15, player 2 columns 16-30.
LAYOUT = {
    0x06: (3, 1, 10, 21), 0x07: (3, 19, 10, 21), 0x08: (4, 2, 8, 19), 0x09: (4, 20, 8, 19),
    0x0A: (10, 1, 13, 13), 0x0B: (10, 16, 13, 13), 0x0C: (10, 2, 8, 12), 0x0D: (10, 20, 8, 12),
    0x0E: (4, 1, 13, 19), 0x0F: (4, 16, 13, 19), 0x14: (18, 2, 8, 5), 0x15: (18, 20, 8, 5),
    0x16: (3, 1, 10, 13), 0x17: (6, 1, 13, 9), 0x19: (10, 1, 13, 13), 0x1A: (12, 2, 12, 5), 0x1B: (14, 2, 8, 5),
    0x1C: (3, 16, 13, 17),  # redrawn every frame, so nothing may overlap it
    0x1D: (2, 12, 4, 8), 0x1E: (13, 14, 4, 8),  # the holes behind the fighters' portraits (their places: asm/text.asm)
    0x20: (17, 8, 14, 5), 0x21: (4, 2, 8, 19), 0x22: (4, 20, 8, 19),
    0x23: (4, 1, 13, 19), 0x24: (4, 16, 13, 19), 0x28: (12, 1, 13, 9), 0x29: (12, 16, 13, 9),
}
# {first window of a list: (first text column inside the frame, letters the green cursor covers, letters that fit)}
LISTS = {0x06: (0, 10, 10), 0x08: (0, 8, 8), 0x0A: (0, 11, 13), 0x0B: (0, 11, 13), 0x0C: (1, 6, 6), 0x0E: (0, 13, 13),
         0x14: (1, 6, 6), 0x16: (0, 10, 10), 0x17: (1, 11, 11), 0x1A: (1, 5, 11), 0x1C: (0, 1, 13), 0x20: (0, 14, 14),
         0x21: (0, 8, 8), 0x23: (0, 13, 13)}
VALUE = 10  # letters in a slot of the settings words (WORD in asm/text.asm)
VALUE_CODES = {0x8006: 0, 0x8007: 4, 0x8008: 8}  # first slot of each menu code
CODE_WIDTH = {0x8001: 5, 0x8002: 1}  # letters a menu code draws; the settings codes draw a word of VALUE_CODES

# ---- fight calls: letters that fit, from the place in asm/text.asm to the screen's edge or the next thing on the row
CALLS = {0x0A: 10, 0x0B: 10, 0x0C: 8, 0x0E: 8, 0x0F: 8, 0x10: 8, 0x11: 8, 0x12: 5, 0x13: 1, 0x14: 1, 0x15: 1, 0x16: 1,
         0x17: 10, 0x18: 10, 0x19: 15, 0x1A: 20, 0x1B: 20, 0x1C: 20, 0x1D: 10, 0x1E: 15, 0x1F: 12, 0x20: 1}
ERASE = {0x0D: 16, 0x21: 20}  # blanks written over a call
# drawn over the call before without a wipe, so blanks fill them up to their limit: FIGHT! over ROUND 1, 19-1C over
# LEVEL UP!; the new level follows call 19, so its blanks go in front. DRAW only needs them to stand in the middle.
PADDED = {0x0B: str.center, 0x17: str.center, 0x19: str.rjust, 0x1A: str.center, 0x1B: str.center, 0x1C: str.center}
CALL_TILES = [t for t in (*range(0x54, 0x8C, 4), *range(0xC0, 0xF8, 4))]  # the old kanji in both fight font sets, 4 tiles each

LETTERS = "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ"
MARKS = {  # punctuation in the style of the game's letters: # ink, o its lower shade
    "!": ["........", "...##...", "...##...", "...##...", "...oo...", "........", "...oo...", "........"],
    "-": ["........", "........", "........", ".#####..", ".ooooo..", "........", "........", "........"],
    ".": ["........", "........", "........", "........", "........", "...oo...", "...oo...", "........"],
    "'": ["...##...", "...##...", "....o...", "........", "........", "........", "........", "........"],
    "/": ["........", ".....##.", "....##..", "...##...", "..oo....", ".oo.....", "oo......", "........"],
    "?": ["........", ".#####..", "##...##.", "....##..", "...oo...", "........", "...oo...", "........"],
    ":": ["........", "...##...", "...##...", "........", "...oo...", "...oo...", "........", "........"],
    "&": ["........", ".###....", "##.##...", ".###....", "oo.oooo.", "oo..oo..", ".ooo.oo.", "........"],
}


def marker(name, limit=None):
    return f"[{name}]{FILLER.capitalize()}" if limit is None else (name.replace(".", " ") + FILLER.replace(" ", ""))[:limit]


# ---- messages
def wrap(text):
    """Filler broken into full lines."""
    lines = [""]
    for word in text.split():
        longer = f"{lines[-1]} {word}".strip()
        lines = lines[:-1] + [longer] if fonts.width(longer) <= LINE else [*lines, word]
    return lines


def message_lines(text):
    """The lines of one message; ValueError when they leave the box."""
    lines = text.split("{nl}")
    if len(lines) > ROWS:
        raise ValueError(f"{len(lines)} lines, the box has {ROWS}")
    for line in lines:
        if fonts.width(line) > LINE:
            raise ValueError(f"{fonts.width(line) - LINE} pixels too wide: {line}")
    return lines


def outline(pixels):
    """The pixels around the letters: the ending's last line stands on a picture. `pixels`: a number for each row."""
    wide = [0, *(row | row << 1 | row >> 1 for row in pixels), 0]
    return [(wide[y] | wide[y + 1] | wide[y + 2]) & ~row for y, row in enumerate(pixels)]


def sheet(lines, paper):
    """The tiles of one message: ink is colour 1, colour 2 the box's paper, or the letters' outline (black) without a box."""
    pixels = []
    for line in lines + [""] * (ROWS - len(lines)):
        pixels += [row << MARGIN for row in fonts.draw(line)]
    edges = outline(pixels)
    out = bytearray()
    for glyphs in range(0, 64, 8):  # a sheet row: 8 glyphs, their upper tiles, then their lower ones
        for half in (0, 8):
            for column in range(16):
                cell = glyphs + column // 2
                top, left = cell // COLUMNS * 16 + half, (cell % COLUMNS * 2 + column % 2) * 8
                for y in range(top, top + 8):
                    ink, edge = (int(f"{rows[y] >> left & 0xFF if y < len(rows) else 0:08b}"[::-1], 2) for rows in (pixels, edges))
                    out += bytes([ink, ~ink & 0xFF if paper else edge])
    assert len(out) == SHEET
    return bytes(out)


def cells():
    """The message that shows a sheet, as text for msgtext.encode()."""
    return "{nl}".join("".join(f"{{{msgtext.cell_to_code(FIRST + r * COLUMNS + c):04X}}}" for c in range(COLUMNS))
                       for r in range(ROWS))


# ---- 8x8 letters
def game_letter(data, ch):
    """8 strings in the style of MARKS, "%" = the letter's own shadow."""
    if ch in MARKS:
        return MARKS[ch]
    at = 0x0C3A00 + 16 * (2 + LETTERS.index(ch))
    return ["".join(".#%o"[data[at + 2 * y] >> 7 - x & 1 | (data[at + 2 * y + 1] >> 7 - x & 1) << 1] for x in range(8))
            for y in range(8)]


def tile(rows):
    """8 strings of 8 characters as a 2bpp tile."""
    return bytes(sum((".#%o".index(c) >> plane & 1) << 7 - x for x, c in enumerate(row)) for row in rows for plane in (0, 1))


def panel_letter(rows):
    """The letter as the panel's own font has it: white all over, colour 3 for the shadow, colour 2 behind."""
    return [row.translate(str.maketrans(".#%o", "%#o#")) for row in rows]


def tall_letter(rows):
    """Twice the height, white, with a shadow to the right and below."""
    ink = [[c in "#o" for c in row] for row in rows for _ in (0, 1)]
    return ["".join("#" if ink[y][x] else "%" if x and ink[y][x - 1] or y and ink[y - 1][x] or x and y and ink[y - 1][x - 1]
                    else "." for x in range(8)) for y in range(16)]


def panel_codes():
    """{char: menu tile} of the letters with the panel behind them: the ones the game has, the rest in the kana's place."""
    old = {ch.upper(): code for code, ch in msgtext.load_pages()["menu"].items() if ch in "ａｂｃｅｌｍｎｏｐｒｓｔｖｘｙ"}
    old = {chr(ord(ch) - 0xFEE0): code for ch, code in old.items()} | {str(n): 0x6B + n for n in range(10)}
    new = [ch for ch in LETTERS + "".join(MARKS) if ch not in old]
    return old | {ch: 0x26 + n for n, ch in enumerate(new)} | {" ": 1}


def clear_codes():
    """The same for the title menu, whose letters stand on the picture."""
    return {ch: 2 + n for n, ch in enumerate(LETTERS)} | {" ": 0, "<": 0x88, ">": 0x89}


def call_codes():
    """{char: upper tile} of the 8x16 letters; the lower one is 2 further, as the game draws a call's second row."""
    return {ch: CALL_TILES[n // 2] + n % 2 for n, ch in enumerate(LETTERS + "".join(MARKS))}


def put_letters(data, out):
    """Redraw the menu font and the fight font."""
    for ch, code in panel_codes().items():
        if 0x26 <= code < 0x61:
            at = 0x0C3C60 + 16 * (code - 0x26)
            out[at:at + 16] = tile(panel_letter(game_letter(data, ch)))
    where = {first + n: src + 16 * n for size, first, src in FIGHT_FONT for n in range(size // 16)}
    for ch, code in call_codes().items():
        tall = tall_letter(game_letter(data, ch))
        for half in (0, 1):
            at = where[code + 2 * half]
            out[at:at + 16] = tile(tall[8 * half:8 * half + 8])
            if ch.isdigit():  # the game has tall ones, for the clock and the bonus list
                old = where[BIG_DIGITS + 2 * int(ch) + half]
                out[at:at + 16] = data[old:old + 16]


BIG_DIGITS = 0x3A  # upper tile of 0; the lower one is the next, then comes 1


def call_word(ch, font):
    """The map word of a call's letter; digits have the colours of the clock."""
    return 0 if ch == " " else (0x2000 if ch.isdigit() else 0x3800) | font[ch]


FIGHT_FONT = [(0x660, 0x26, 0x0C4280), (0x380, 0xC0, 0x0C4FC0)]  # the pieces font sets 00 and 06 share


# ---- menus
def menu_codes(text, font):
    """The codes of a menu line; KeyError on a character without a tile."""
    out = []
    for code, ch in re.findall(r"\{([^}]*)\}|(.)", text):
        out += [int(c, 16) for c in code.split()] if code else [font[ch]]
    return out


def menu_width(text, values):
    """Letters a menu line covers, with every number and setting at its widest."""
    total = len(re.sub(r"\{[^}]*\}", "", text))
    for code in re.findall(r"\{([0-9A-F]{4})", text):
        code = int(code, 16)
        total += values[code] if code in values else CODE_WIDTH.get(code, 3)
    return total


def latin(entry):
    """The line has no kana or kanji and no English, which only moves its letters: it stays as it is. The dot ・ (between ヺ and ー) is neither."""
    return not entry["en"] and not re.search(r"[぀-ヺー-ヿ一-鿿ｦ-ﾟ]", re.sub(r"\{[^}]*\}", "", entry["jp"]))


def limit(entry):
    """Letters a line that is not a message may take; None for messages (LINE pixels, ROWS lines) and lines that stay."""
    if entry["id"][0] == "M" or latin(entry):
        return None
    if entry["id"][0] == "V":
        return VALUE
    if entry["id"][0] == "C":
        return CALLS.get(int(entry["id"][1:], 16))
    return LISTS[int(entry["id"][1:3], 16)][2]


def problems(entry, text, values=None):
    """What is wrong with one English line of any kind; [] when it can be drawn and fits. `values`: value_widths()."""
    if entry["id"][0] == "M":
        try:
            for line in message_lines(text):
                fonts.draw(line)
        except KeyError as error:
            return [f"no letter {error} in the message font"]
        except ValueError as error:
            return [str(error)]
        return []
    most, font = limit(entry), call_codes() | {" ": 0} if entry["id"][0] == "C" else panel_codes()
    if entry["id"].startswith("W20"):
        font = clear_codes()
    missing = sorted(set(re.sub(r"\{[^}]*\}", "", text)) - set(font))
    out = [f"no letter for {missing}: capitals, digits and {' '.join(MARKS)} only"] if missing else []
    size = menu_width(text, values or dict.fromkeys(VALUE_CODES, 0))
    return out + ([f"{size} letters, room for {most}"] if most and size > most else [])


def value_widths(texts):
    """{menu code: letters of its longest setting}"""
    return {code: max(len(t) for i, t in texts.items() if i.startswith(f"V{code:04X}")) for code in VALUE_CODES}


# ---- all together
def english(script, markers=False):
    """{id: text} for every line that changes: the English, or a marker as long as the box where there is none yet."""
    out = {}
    for i, entry in script.items():
        if i[0] == "M":
            if int(i[1:], 16) not in (*STAFF, *BLANK):
                out[i] = entry["en"] if entry["en"] and not markers else "{nl}".join(wrap(marker(i))[:ROWS])
        elif limit(entry):
            codes = "".join(re.findall(r"\{800[0-8][^}]*\}", entry["jp"]))
            room = limit(entry) - menu_width(codes, dict.fromkeys(VALUE_CODES, VALUE))
            out[i] = entry["en"] if entry["en"] and not markers else marker(i, room) + codes
    return out


def apply(parts, texts, script):
    """repack.py's parts with the English in place; messages point at the shared list of cells."""
    new, shared = dict(parts), 1
    new["messages"] = [(cells(), {}) if i == shared else shared if f"M{i:02X}" in texts else old
                       for i, old in enumerate(parts["messages"])]
    new["window_texts"] = dict(parts["window_texts"])
    for key, ids in extract.window_lists(parts).items():
        header, items = parts["window_texts"][key]
        font = panel_codes() if any(1 in item for item in items) or ids[0] != 0x20 else clear_codes()
        lines = [f"W{ids[0]:02X}.{n:02d}" for n in range(len(items))]
        items = [menu_codes(texts[i], font) if i in texts else item for i, item in zip(lines, items)]
        if ids[0] in LISTS:
            column, cursor, _ = LISTS[ids[0]]
            header = repack.words([2 * 64 + 2 * (1 + column), 2 * cursor]) + header[4:]
        new["window_texts"][key] = (header, items)
    new["windows"] = [(2 * (32 * LAYOUT[i][0] + LAYOUT[i][1]), *LAYOUT[i][2:], *old[3:]) if i in LAYOUT else old
                      for i, old in enumerate(parts["windows"])]
    new["pictures"] = gfx.redraw(parts["pictures"])
    new["values"] = {}  # asm/text.asm has its own table
    calls, font = list(parts["calls"]), call_codes()
    for i in range(len(calls)):
        if i in ERASE:
            calls[i] = (0, [0] * ERASE[i])
        elif f"C{i:02X}" in texts:
            text = texts[f"C{i:02X}"]
            if i in PADDED:
                text = PADDED[i](text, CALLS[i])
            calls[i] = (0, [call_word(ch, font) for ch in text])
    return new | {"calls": calls, "pools": POOLS}


def quote_times(texts):
    """How long each fight quote stays, a byte a message in units of 2 frames: 4 words a second and half a second to look,
    never less than the original's 120 frames."""
    words = [len(texts.get(f"M{i:02X}", "").replace("{nl}", " ").split()) for i in range(msgtext.COUNT)]
    return bytes(max(60, min(255, (30 + 15 * n) // 2)) for n in words)


def value_table(texts, parts):
    """The tables of asm/text.asm: the settings words, VALUE codes each (FFFF after the last), difficulty, time, sound; then
    quote_times()."""
    out, font = b"", panel_codes()
    for code in VALUE_CODES:
        for n, old in enumerate(parts["values"][code]):
            codes = menu_codes(texts[f"V{code:04X}.{n}"], font) if f"V{code:04X}.{n}" in texts else old
            out += repack.words(codes + [0xFFFF] * (VALUE - len(codes)))
    return out + quote_times(texts)


def assemble(path, values, *options):
    """Put asm/text.asm onto the ROM at `path`. `values`: value_table(), in a file of its own beside it, as builds may run side by side."""
    table = path.with_suffix(".values").resolve()
    table.write_bytes(values)
    try:
        subprocess.run([ASAR, "--fix-checksum=off", *options, f"-Dvalues={table.as_posix()}", ROOT / "asm" / "text.asm", path], check=True)
    finally:
        table.unlink()


def build(data, script, out, markers=False):
    """Write the English ROM to `out`. ValueError lists every line that can't be drawn or doesn't fit."""
    texts, parts = english(script, markers), repack.unpack(data)
    values = value_widths({i: texts.get(i, e["jp"]) for i, e in script.items()})
    if wrong := [f"{i}: {p}" for i, text in texts.items() for p in problems(script[i], text, values)]:
        raise ValueError("\n".join(wrong))
    rom = bytearray(repack.pack(data, apply(parts, texts, script)).ljust(SIZE, b"\xff"))
    put_letters(data, rom)
    for start, end in (repack.WINDOWS, repack.CALLS):  # the old Japanese, which nothing points to any more
        rom[start:end] = b"\xff" * (end - start)
    for i in range(msgtext.COUNT):
        if i not in STAFF:
            lines = message_lines(texts.get(f"M{i:02X}", ""))
            at = SHEETS + SHEET * i
            rom[at:at + SHEET] = sheet(lines, script[f"M{i:02X}"]["box"] != "win27")
    out.parent.mkdir(exist_ok=True)
    out.unlink(missing_ok=True)  # a failed build must not leave the last one
    work = out.with_suffix(".tmp")
    work.write_bytes(rom)
    assemble(work, value_table(texts, parts))
    built, total = snes_checksum(work.read_bytes())
    work.unlink()
    out.write_bytes(built)
    return total
