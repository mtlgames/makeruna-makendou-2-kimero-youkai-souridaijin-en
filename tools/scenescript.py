"""Who shows which message, in which font (docs/re/engine.md, text.md).

    scenescript.py          each cutscene script of bank $03: font set, window, message ids, packed pictures
    scenescript.py --tsv    write docs/re/strings.tsv: every message with where it is used, its fonts and its text"""
import sys

from msgtext import BANK, ROOT, decode, load_pages, pointers, rom, slot_maps

SCRIPTS, SETS, BOXES, SCENES = 0x0181DA, 0x00A75D, 0x00A7C6, 15
FIGHTERS = 10
# operand bytes per opcode (jump table $01:9C9C)
ARGS = {0x00: 0, 0x02: 2, 0x04: 5, 0x06: 3, 0x08: 5, 0x0A: 3, 0x0C: 9, 0x0E: 3, 0x10: 3, 0x12: 2, 0x14: 6, 0x16: 5, 0x18: 2,
        0x1A: 2, 0x1C: 2, 0x1E: 2, 0x20: 1, 0x22: 0, 0x24: 3, 0x26: 2, 0x28: 0, 0x2A: 2, 0x2C: 0, 0x2E: 2, 0x30: 0, 0x32: 0,
        0x34: 2, 0x36: 0, 0x38: 0, 0x3A: 2, 0x3C: 2, 0x3E: 2, 0x40: 0}
# font set -> pages of tbl/jp.tbl at codes 0000, 0200, 0280
FONTS = {0x1C: ("kana", "s1"), 0x1E: ("kana", "s2"), 0x20: ("kana", "s3"), 0x22: ("kana", "s4"), 0x24: ("kana", "s5"),
         0x26: ("intro",), 0x28: ("ending",), 0x2A: ("staff",)}


def walk(data, scene):
    """[(file offset, opcode, operand bytes)] up to the first 00."""
    at = 0x010000 + (data[SCRIPTS + 2 * scene] | data[SCRIPTS + 2 * scene + 1] << 8)
    out = []
    while True:
        op = data[at]
        out.append((at, op, data[at + 1:at + 1 + ARGS[op]]))  # KeyError = lost sync
        if op == 0:
            return out
        at += 1 + ARGS[op]


def blocks(data, scene):
    """[(tiles, file offset, WRAM destination)] of the packed pictures ($01:98B4, table $03:8000)."""
    at, out = 0x010000 + (data[0x018000 + 2 * scene] | data[0x018001 + 2 * scene] << 8), []
    while tiles := data[at] | data[at + 1] << 8:
        out.append((tiles, (data[at + 4] & 0x7F) << 15 | (data[at + 2] | data[at + 3] << 8) & 0x7FFF,
                    data[at + 5] | data[at + 6] << 8 | data[at + 7] << 16))
        at += 8
    return out


def scenes(data):
    """{scene: (font set, window, [message ids])}"""
    return {s: (data[SETS + 2 * s], data[BOXES + s], [a[0] for _, op, a in walk(data, s) if op in (0x20, 0x24)])
            for s in range(SCENES)}


def usage(data):
    """{message id: ([where], fonts)} from the scripts and the fight-quote tables at $02:9170."""
    use = {}

    def add(msg, where, fonts):
        old = use.setdefault(msg, ([], fonts))
        assert old[1] == fonts or msg in (0x00, 0x84), f"{msg:02X}: {old[1]} and {fonts}"
        if where not in old[0]:
            old[0].append(where)

    def table(addr):
        return data[BANK + addr:]

    def quote(msg, who, where, right=False):  # right: the speaker's kanji are in the second fighter's page (code 0280)
        add(msg, f"{where} f{who}", ("kana", "-", f"c{who}") if right else ("kana", f"c{who}"))

    add(0x00, "blank", ("kana",))
    for s, (fset, _, ids) in scenes(data).items():
        for m in ids:
            add(m, f"scene {s:X}", FONTS[fset])
    for i in range(27):  # story: foe, player, foe; the last fight player, foe, player
        who = 0 if (i % 3 == 1) != (i >= 24) else i // 3 + 1
        quote(table(0x9170)[i], who, f"before fight {i // 3 + 1}", who > 0)
    for i in range(2 * FIGHTERS):
        if i // 2 != 4:  # fighter 4 has no versus quotes
            quote(table(0x918B)[i], i // 2, "versus " + ("1P" if i % 2 == 0 else "2P"), i % 2 == 1)
    for i in range(9):
        quote(table(0x919F)[i], 0, f"won fight {i + 1}")
        quote(table(0x91A8)[i], i + 1, f"lost fight {i + 1}")
    for i in range(FIGHTERS):
        if i != 4:
            quote(table(0x91B1)[i], i, "versus win")
    for m, where in ((0x0D, "continue?"), (0x0E, "continue: yes"), (0x0F, "continue: no")):
        quote(m, 0, where, True)
    for m in range(0x96, 0x9F):
        add(m, "extra screen" if m < 0x9E else "extra screen end", ("kana",))
    return use


def rows(data):
    pages, use = load_pages(), usage(data)
    for i, p in enumerate(pointers(data)):
        where, fonts = use.get(i, (["unused?"], ("kana",)))
        text, used = decode(data, BANK + p, slot_maps(pages, fonts))
        yield f"{i:02X}", f"{p:04X}", str(used), ",".join(fonts), "; ".join(where), text


if __name__ == "__main__":
    R = rom()
    if "--tsv" in sys.argv:
        lines = ["id\taddr\tbytes\tfonts\twhere\tjp"] + ["\t".join(r) for r in rows(R)]
        (ROOT / "docs" / "re" / "strings.tsv").write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
    else:
        for s, (fset, box, ids) in scenes(R).items():
            ops = walk(R, s)
            print(f"scene {s:X} set {fset:02X} window {box:02X} script {ops[0][0]:06X}-{ops[-1][0]:06X} "
                  + " ".join(f"{i:02X}" for i in ids))
            print("    pictures " + " ".join(f"{at:06X}x{n:X}>{to:06X}" for n, at, to in blocks(R, s)))
