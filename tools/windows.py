"""List the menu windows of the table at $02:C000 with their items (8x8 menu font, docs/re/text.md)."""
import re
import unicodedata

from msgtext import BANK, load_pages, rom

TABLE, COUNT = 0x014000, 45
NUMBER = (0x8000, 0x8001, 0x8002, 0x8003)  # followed by an operand word that the length does not count


def w(data, a):
    return data[a] | data[a + 1] << 8


def items_at(data, addr):
    """([[words of an item]], file offset past the list) for the item list at $02:addr."""
    t = BANK + addr
    at, items = t + 8, []
    for _ in range((data[t + 6] + 1) * (data[t + 7] + 1)):
        n, words = data[at], []
        assert data[at + 1] == 0
        at += 2
        for _ in range(n):
            words.append(w(data, at))
            at += 2
            if words[-1] in NUMBER:
                words.append(w(data, at))
                at += 2
        items.append(words)
    return items, at


def windows(data):
    """[(id, tilemap offset, width, height, text address, items or None when it shows message $07FD)]"""
    out = []
    for i in range(COUNT):
        a = TABLE + 8 * i
        text = w(data, a + 6)
        items = None if data[BANK + text + 6] & 0x80 else items_at(data, text)[0]
        out.append((i, w(data, a), data[a + 2], data[a + 3], text, items))
    return out


def item_text(words, menu):
    """One item as script text: か + 8004 reads が, a letter with no such form keeps ﾞ / ﾟ; "{8002 0060}" = the number at 0060."""
    out, at = "", 0
    while at < len(words):
        c, at = words[at], at + 1
        if c in NUMBER:
            out, at = f"{out}{{{c:04X} {words[at]:04X}}}", at + 1
        else:
            out += {0x8004: "\u3099", 0x8005: "\u309a"}.get(c) or menu.get(c) or f"{{{c:04X}}}"
    return unicodedata.normalize("NFC", out).replace("\u3099", "ﾞ").replace("\u309a", "ﾟ")


def item_words(text, menu):
    """The codes of item_text()'s text; KeyError on a character the menu font lacks."""
    back = {ch: code for code, ch in menu.items()} | dict.fromkeys("\u3099ﾞ", 0x8004) | dict.fromkeys("\u309aﾟ", 0x8005)
    out = []
    for code, ch in re.findall(r"\{([^}]*)\}|(.)", unicodedata.normalize("NFD", text)):
        out += [int(c, 16) for c in code.split()] if code else [back[ch]]
    return out


def menu_font(items):
    """{tile: char} for one list. Its space "　" is the panel's tile 1, or the clear tile 0 in lists that use no tile 1."""
    space = 1 if items is None or any(1 in it for it in items) else 0
    return load_pages()["menu"] | {space: "　"}


if __name__ == "__main__":
    R = rom()
    seen = {}
    for i, pos, wd, ht, text, items in windows(R):
        head = f"{i:02X} at {pos:04X} {wd}x{ht} {text:04X}"
        if items is None:
            print(head, "message $07FD")
        elif text in seen:
            print(head, f"= window {seen[text]:02X}")
        else:
            seen[text] = i
            print(head, f"ends {items_at(R, text)[1] - BANK:04X}", " | ".join(item_text(it, menu_font(items)) for it in items))
