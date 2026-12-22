"""Fight names and judge's calls: pointer table $85:8028 (docs/re/text.md). Prints id, address, text.

An entry is a count byte, then tilemap words. Count below 80: that many 8x8 letters (tile 0C = A). Count with bit 7: 16x16
glyphs, the word is the first of 4 tiles in a row (t, t+1 over t+2, t+3), 0000 = a blank 16 px."""
from msgtext import rom

BANK, TABLE, COUNT = 0x028000 - 0x8000, 0x028028, 34
GLYPHS = "一二三四本目負力引き分け完勝元気魔剣時間合計レベルＵＰ！がになったし防御乱入者だま"  # tile 54, 58, 5C, ...


def entries(data):
    """[(id, address, bytes, text)]"""
    out = []
    for i in range(COUNT):
        addr = data[TABLE + 2 * i] | data[TABLE + 2 * i + 1] << 8
        n, text = data[BANK + addr], ""
        for k in range(n & 0x7F):
            word = data[BANK + addr + 1 + 2 * k] | data[BANK + addr + 2 + 2 * k] << 8
            tile = word & 0x3FF
            if word == 0:
                text += "　"
            elif n & 0x80:
                assert word >> 10 == 0x0E and tile % 4 == 0, f"{addr:04X}: {word:04X}"
                text += GLYPHS[(tile - 0x54) // 4]
            else:
                text += chr(ord("A") + tile - 0x0C)
        out.append((i, addr, 1 + 2 * (n & 0x7F), text))
    return out


def encode(text, big):
    """The tilemap words of entries()' text."""
    return [0 if ch == "　" else 0x3854 + 4 * GLYPHS.index(ch) if big else 0x300C + "ABCDEFGHIJKLMNOPQRSTUVWXYZ".index(ch)
            for ch in text]


if __name__ == "__main__":
    for i, addr, size, text in entries(rom()):
        print(f"{i:02X} {addr:04X} {size:2d} {text}")
