"""The message font (fonts/dialogue.bdf, ASCII only). Source and licence: docs/fonts.md."""
from functools import cache
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
HEIGHT, BASELINE = 16, 12  # rows of a text line, rows above the letters' foot


@cache
def dialogue():
    """{char: (advance, [one byte of pixels per row, bit 7 = left])}"""
    glyphs, code, rows = {}, None, None
    for line in (ROOT / "fonts" / "dialogue.bdf").read_text(encoding="utf-8").splitlines():
        key, *args = line.split()
        if key == "ENCODING":
            code = int(args[0])
        elif key == "DWIDTH":
            advance = int(args[0])
        elif key == "BBX":
            w, h, left, bottom = map(int, args)
        elif key == "BITMAP":
            rows = []
        elif key == "ENDCHAR":
            cell, top = [0] * HEIGHT, BASELINE - bottom - h
            assert left >= 0 and left + w <= 8 and (not h or 0 <= top <= HEIGHT - h), f"{code:#x} leaves its cell"
            cell[top:top + h] = [row >> left for row in rows]
            glyphs[chr(code)], rows = (advance, cell), None
        elif rows is not None:
            rows.append(int(key, 16))
    return glyphs


def width(text):
    """Pixels a line takes, without the blank column after its last letter."""
    return max(sum(dialogue()[ch][0] for ch in text) - 1, 0)


def draw(text):
    """The line as HEIGHT numbers, one per pixel row; bit 0 = the pixel at x 0. KeyError on a character the font lacks."""
    out, x = [0] * HEIGHT, 0
    for ch in text:
        advance, cell = dialogue()[ch]
        for y, row in enumerate(cell):
            out[y] |= int(f"{row:08b}"[::-1], 2) << x
        x += advance
    return out
