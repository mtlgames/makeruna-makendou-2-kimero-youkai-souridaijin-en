"""Message-box text codec (docs/re/text.md). msgtext.py prints every message of the table at $02:CB1F.

A message is [columns-1][rows-1] (bytes), then per row [length][0] and `length` 16-bit codes. A code is the top-left tile
of a 16x16 glyph: 0000-01FF first font page(s), 0200 up the kanji page, 0280 up the second fighter's page. Which pages are
loaded depends on the scene, so decode() takes them: (page for 0000, page for 0200, page for 0280 or None)."""
import glob
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TABLE, COUNT = 0x014B1F, 159  # $02:CB1F
BANK = 0x010000 - 0x8000  # bank $02: file offset = BANK + address


def rom():
    return Path(glob.glob(str(ROOT / "rom" / "*.sfc"))[0]).read_bytes()


def load_pages():
    pages, cur = {}, None
    for ln in (ROOT / "tbl" / "jp.tbl").read_text(encoding="utf-8").splitlines():
        if ln.startswith("@"):
            cur = pages.setdefault(ln[1:].split()[0], {})
        elif ln and not ln.startswith("#"):
            cell, text = ln.split(" ", 1)
            for i, ch in enumerate(text):
                assert int(cell, 16) + i not in cur, ln
                cur[int(cell, 16) + i] = ch
    return pages


def code_to_cell(code):
    return code // 32 * 8 + code % 32 // 2


def cell_to_code(cell):
    return cell // 8 * 32 + cell % 8 * 2


def slot_maps(pages, slots):
    """{code: char} for one scene's font set. The set's own space (□ with the box background, else the clear ■) is "　"."""
    out = {}
    for base, name in zip((0, 0x200, 0x280), slots):
        for cell, ch in ({} if name == "-" else pages[name]).items():  # "-" = page not used
            out[base + (cell if name in ("menu", "staff") else cell_to_code(cell))] = ch
    space = "□" if "□" in out.values() else "■"
    return {code: "　" if ch == space else ch for code, ch in out.items()}


def decode(data, pos, codes):
    """(text, bytes used). Rows are split by {nl}; codes with no glyph come out as {XXXX}."""
    start, rows = pos, []
    assert data[pos] == 0, f"{pos:06X}: columns byte {data[pos]}"
    count, pos = data[pos + 1] + 1, pos + 2
    for _ in range(count):
        n = data[pos]
        assert data[pos + 1] == 0, f"{pos:06X}: length high byte"
        pos += 2
        words = [data[pos + 2 * i] | data[pos + 2 * i + 1] << 8 for i in range(n)]
        rows.append("".join(codes.get(w, f"{{{w:04X}}}") for w in words))
        pos += 2 * n
    return "{nl}".join(rows), pos - start


def encode(text, codes):
    back = {}
    for code, ch in codes.items():
        assert ch not in back, f"{ch} twice in one font set"
        back[ch] = code
    rows, out = text.split("{nl}"), bytearray()
    out += bytes([0, len(rows) - 1])
    for row in rows:
        words, i = [], 0
        while i < len(row):
            if row[i] == "{":
                words.append(int(row[i + 1:i + 5], 16))
                i += 6
            else:
                words.append(back[row[i]])
                i += 1
        out += bytes([len(words), 0]) + b"".join(w.to_bytes(2, "little") for w in words)
    return bytes(out)


def pointers(data):
    return [data[TABLE + 2 * i] | data[TABLE + 2 * i + 1] << 8 for i in range(COUNT)]


if __name__ == "__main__":
    R, P = rom(), load_pages()
    slots = tuple(sys.argv[1:4]) or ("kana",)
    for i, p in enumerate(pointers(R)):
        text, used = decode(R, BANK + p, slot_maps(P, slots))
        print(f"{i:02X} {p:04X} {used:3d} {text.replace('{nl}', ' / ')}")
