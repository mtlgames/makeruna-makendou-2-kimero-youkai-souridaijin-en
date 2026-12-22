"""Text the tables miss: scan the whole ROM for byte runs shaped like each text system, outside the ranges script/ covers.

Prints file offset, system and a rough reading; a reader decides (tile data and tables give false hits).
Limit: strings of 1-2 characters and glyphs built by code don't show here; the marker build shows those."""
import battletext
import repack
from msgtext import load_pages, rom

KANA = {t: c for t, c in load_pages()["menu"].items() if "ぁ" <= c <= "ー"} | {0x8004: "゛", 0x8005: "゜"}


def word(data, at):
    return data[at] | data[at + 1] << 8


def covered():
    known = set()
    for lo, hi in repack.TEXT_RANGES:
        known.update(range(lo, hi))
    return known


def runs(data, char, known, least):
    """[(offset, reading)] of maximal runs of 16-bit words that char() reads, with `least` different characters."""
    for start in (0, 1):
        at = start
        while at + 1 < len(data):
            text, first = "", at
            while at + 1 < len(data) and at not in known and (c := char(word(data, at))):
                text += c
                at += 2
            if len(set(text) - {"_"}) >= least:
                yield first, text
            at += 2


def messages(data, known):
    """Offsets where a whole message parses: [0][rows-1] then rows [length][0] of codes below 0300, 6 codes or more."""
    for start in range(len(data) - 64):
        if data[start] or data[start + 1] > 7 or start in known or not data[start + 2] or data[start + 3]:
            continue
        at, codes = start + 2, []
        for _ in range(data[start + 1] + 1):
            n = data[at] if at + 1 < len(data) and data[at + 1] == 0 else 0
            row = [word(data, at + 2 + 2 * k) for k in range(n)] if at + 2 + 2 * n <= len(data) else []
            if not 1 <= n <= 24 or any(c >= 0x300 or c & 0x11 for c in row):  # a glyph starts on an even tile and row
                break
            codes += row
            at += 2 + 2 * n
        else:
            if len(codes) >= 6 and len(set(codes)) >= 4:
                yield start, " ".join(f"{c:03X}" for c in codes[:12])


if __name__ == "__main__":
    R, KNOWN = rom(), covered()
    for at, text in runs(R, lambda w: KANA.get(w) or ("_" if w in (0, 1) else None), KNOWN, 3):
        print(f"{at:06X} menu    {text}")
    glyphs = {0x3800 + 0x54 + 4 * i: c for i, c in enumerate(battletext.GLYPHS)}
    for at, text in runs(R, lambda w: glyphs.get(w), KNOWN, 2):
        print(f"{at:06X} call    {text}")
    for at, text in messages(R, KNOWN):
        print(f"{at:06X} message {text}")
