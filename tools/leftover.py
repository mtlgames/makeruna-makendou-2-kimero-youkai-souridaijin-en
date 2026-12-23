"""Japanese left in the build: search it for the codes of every Japanese row of text in the dump.

    python -X utf8 tools/leftover.py [build/makendou2_en.sfc]     exit 1: a row is still there

The skill's jp_left.py can't do this job: a code means another letter in each font set, and it finds nothing in the dump
either. Every row is searched in the dump first, so an empty result means something.
shortcut: rows of fewer than 3 letters are not searched (4 bytes hit pictures by chance); test_writes.py reads those
through the game's own tables."""
import sys

import battletext
import extract
import msgtext
import repack

LEAST = 3


SOUND = repack.VALUES[0x8008][0]  # the old sound words: asm/text.asm replaces their only reader


def japanese(text):
    return any("ぁ" <= c <= "ヿ" and c != "・" or "一" <= c <= "鿿" for c in text)


def without_dead_text(built, dump):
    """The build without the Japanese the game never reads: the menu lists nothing points to and the old sound words."""
    for key, size in repack.UNUSED_WINDOWS.items():
        old = dump[msgtext.BANK + key:msgtext.BANK + key + size]
        assert built.count(old) == 1, f"${key:04X}"
        built = built.replace(old, bytes(size))
    return built[:SOUND] + bytes(16) + built[SOUND + 16:]


def rows(dump):
    """{bytes: "id text"} of every Japanese row; blanks around a row are not part of it."""
    parts, script, found = repack.unpack(dump), extract.load(), {}

    def add(key, text, codes):
        blank = {0, 1, 2}
        while codes and codes[0] in blank:
            codes = codes[1:]
        while codes and codes[-1] in blank:
            codes = codes[:-1]
        if japanese(text) and len(codes) >= LEAST:
            found.setdefault(repack.words(codes), f"{key} {text}")

    for i, (text, codes) in enumerate(parts["messages"]):
        for row in text.split("{nl}"):
            data = msgtext.encode(row, codes)[4:]  # behind [columns][rows][length][0]
            add(f"M{i:02X}", row, [repack.w(data, at) for at in range(0, len(data), 2)])
    for key, ids in extract.window_lists(parts).items():
        for n, item in enumerate(parts["window_texts"][key][1]):
            name = f"W{ids[0]:02X}.{n:02d}"
            add(name, script[name]["jp"], item)
    for code, values in parts["values"].items():
        for n, value in enumerate(values):
            name = f"V{code:04X}.{n}"
            add(name, script[name]["jp"], value)
    for i, (_, codes) in enumerate(parts["calls"]):
        add(f"C{i:02X}", battletext.entries(dump)[i][3], codes)
    return found


if __name__ == "__main__":
    dump = msgtext.rom()
    built = without_dead_text((msgtext.ROOT / (sys.argv[1] if len(sys.argv) > 1 else "build/makendou2_en.sfc")).read_bytes(), dump)
    wanted = rows(dump)
    lost = [name for data, name in wanted.items() if data not in dump]
    assert wanted and not lost, f"not found in the dump itself: {lost}"
    left = [f"{built.index(data):06X} {name}" for data, name in wanted.items() if data in built]
    print("\n".join(left))
    print(f"{len(left)} of {len(wanted)} Japanese rows left in the build")
    sys.exit(bool(left))
