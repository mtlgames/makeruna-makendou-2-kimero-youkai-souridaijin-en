"""List the menu windows of the table at $02:C000 with their items (8x8 menu font, docs/re/text.md)."""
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


def show(words, menu):
    out, skip = "", False
    for c in words:
        out += f"{{{c:04X}}}" if skip or c not in menu and c not in (0x8004, 0x8005) else menu.get(c) or "゛゜"[c - 0x8004]
        skip = c in NUMBER
    return out


if __name__ == "__main__":
    R, menu = rom(), load_pages()["menu"]
    seen = {}
    for i, pos, wd, ht, text, items in windows(R):
        head = f"{i:02X} at {pos:04X} {wd}x{ht} {text:04X}"
        if items is None:
            print(head, "message $07FD")
        elif text in seen:
            print(head, f"= window {seen[text]:02X}")
        else:
            seen[text] = i
            print(head, f"ends {items_at(R, text)[1] - BANK:04X}", " | ".join(show(it, menu) for it in items))
