"""The English build: it writes only where it may, no jump lands inside a hook, and no text the game can reach is Japanese."""
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
if not list((ROOT / "rom").glob("*.sfc")):
    pytest.skip("no ROM", allow_module_level=True)

import battletext  # noqa: E402
import english  # noqa: E402
import extract  # noqa: E402
import gfx  # noqa: E402
import msgtext  # noqa: E402
import packtiles  # noqa: E402
import repack  # noqa: E402
import romdiff  # noqa: E402
import windows  # noqa: E402

R, SCRIPT = msgtext.rom(), extract.load()
JUMPS = {0x10, 0x30, 0x50, 0x70, 0x80, 0x90, 0xB0, 0xD0, 0xF0}  # branches with a one-byte distance
# bytes that only look like a jump into a hook, each one read in a disassembly: {offset: what is there}
NOT_JUMPS = {0x00248E: "operand of LDA $62", 0x002C8C: "operand of REP #$10", 0x00343E: "operand of JSL $018009",
             0x00354A: "operand of LDA $00C1B0,X", 0x003739: "operand of SEP #$30", 0x0075EA: "operand of LDA $1000,X", 0x007726: "operand of STA $1000,Y",
             0x00C6FF: "operand of STA $80, then LDA #$09",
             0x00772E: "end of the old settings code, which only the hook's own table reached",
             0x108660: "picture data", 0x1CA894: "picture data", 0x1CD892: "picture data", 0x1CD897: "picture data"}
# operation codes with a three-byte address
LONG = {0x22, 0x5C, *range(0x0F, 0x100, 0x10)}
# the same for bytes that only look like a long address in the old text
NOT_READERS = {0x00F804: "operand of STA $CF, then LDA #$80", 0x03029A: "table of 16-bit addresses that go up",
               # records of 10 bytes: colours in the ROM, their place in a buffer ($DB00, $DB20: 16 colours apart), speed, count
               0x0286BB: "colour fade", 0x0286C5: "colour fade", 0x028867: "colour fade", 0x028871: "colour fade"}


@pytest.fixture(scope="module")
def rom(tmp_path_factory):
    out = tmp_path_factory.mktemp("build") / "en.sfc"
    english.build(R, SCRIPT, out)
    return out.read_bytes()


@pytest.fixture(scope="module")
def hooks(tmp_path_factory):
    """[(start, end)] of every byte asm/text.asm writes: those that change when it goes onto an all-00 or an all-FF ROM."""
    written = set()
    for fill in (0, 0xFF):
        path = tmp_path_factory.mktemp("asm") / "fill.sfc"
        path.write_bytes(bytes([fill]) * english.SIZE)
        english.assemble(path, english.value_table(english.english(SCRIPT), repack.unpack(R)), "--no-title-check")
        written |= {i for i, byte in enumerate(path.read_bytes()) if byte != fill}
    spans = []
    for at in sorted(written):
        if spans and at == spans[-1][1]:
            spans[-1][1] = at + 1
        else:
            spans.append([at, at + 1])
    return spans


def test_writes_stay_in_their_places(rom, hooks):
    allowed = [repack.MESSAGES, repack.WINDOWS, repack.CALLS, *hooks,
               english.POOLS["calls"],
               (0x007FDC, 0x007FE0),  # checksum
               (english.SHEETS, english.SHEETS + english.SHEET * msgtext.COUNT)]
    allowed += [(at, at + size) for at, size in ((msgtext.TABLE, 2 * msgtext.COUNT), (windows.TABLE, 8 * windows.COUNT),
                                                 (battletext.TABLE, 2 * battletext.COUNT))]
    allowed.append((0x0C3C60, 0x0C3C60 + 16 * (0x61 - 0x26)))  # menu letters in the kana's place
    allowed += [(src + 16 * (t - first), src + 16 * (t - first + 4)) for size, first, src in english.FIGHT_FONT
                for t in english.CALL_TILES if first <= t < first + size // 16]  # call letters in the kanji's place
    tiles = repack.picture_sizes(R)
    allowed += [(at, at + 32 * repack.SPRITES[at] if at in repack.SPRITES else packtiles.block_end(R, at, tiles[at]))
                for row in gfx.layout().values() for at in set(gfx.blocks(row))]
    errors, changed = romdiff.check(R, rom, [range(*span) for span in allowed], [])
    assert not errors and changed


def test_no_jump_lands_inside_a_hook(hooks):
    """Every byte of the dump read as if it were a jump: one that lands past the first byte of replaced code is listed."""
    code = [span for span in hooks if span[1] <= 0x040000 and span[0] != 0x007FD7]
    inside = {at for start, end in code for at in range(start + 1, end)}
    found = {}
    for bank in sorted({start & ~0x7FFF for start, _ in code}):
        for at in range(bank, bank + 0x7FFD):
            if any(start <= at < end for start, end in code):
                continue
            op, near = R[at], repack.w(R, at + 1)
            if op in JUMPS:
                to = at + 2 + (R[at + 1] ^ 0x80) - 0x80
            elif op in (0x82, 0x62):  # BRL, PER
                to = bank + (at + 3 - bank + near & 0xFFFF)
            elif op in (0x20, 0x4C) and near >= 0x8000:  # JSR, JMP
                to = bank + (near & 0x7FFF)
            else:
                continue
            if to in inside:
                found[at] = to
    for at in range(len(R) - 3):  # JSL, JML from any bank
        if R[at] in (0x22, 0x5C) and R[at + 2] & 0x80 and (to := repack.picture_at(R, at - 1)) in inside:
            found[at] = to
    assert {f"{at:06X}": f"{to:06X}" for at, to in found.items() if at not in NOT_JUMPS} == {}


def test_no_code_names_an_old_text_address(rom):
    """Every byte of the code banks read as if it took a long address: one in the old text is listed. 16-bit addresses are not scanned."""
    old = {at for span in (repack.MESSAGES, repack.WINDOWS, repack.CALLS) for at in range(*span)}
    found = {at: to for at in range(0x040000)
             if rom[at] in LONG and rom[at + 2] & 0x80 and (to := repack.picture_at(rom, at - 1)) in old}
    assert {f"{at:06X}": f"{to:06X}" for at, to in found.items() if at not in NOT_READERS} == {}


def test_no_japanese_in_reach(rom):
    """Every message, menu line, setting and call the tables of the built ROM point at, against what the script says."""
    texts = english.english(SCRIPT)
    assert not [i for i in texts if not SCRIPT[i]["en"]]
    shared, table = msgtext.encode(english.cells(), {}), msgtext.pointers(rom)
    for i in range(msgtext.COUNT):
        if i not in english.STAFF and i not in english.BLANK:
            assert rom[msgtext.BANK + table[i]:][:len(shared)] == shared, f"M{i:02X}"
            assert rom[english.SHEETS + english.SHEET * i:][:english.SHEET] == \
                english.sheet(english.message_lines(SCRIPT[f"M{i:02X}"]["en"]), SCRIPT[f"M{i:02X}"]["box"] != "win27"), f"M{i:02X}"
    old = {i: items for i, *_, items in windows.windows(R)}
    panel, clear = {c: ch for ch, c in english.panel_codes().items()}, {c: ch for ch, c in english.clear_codes().items()}
    seen = 0
    for ids in extract.window_lists(repack.unpack(R)).values():
        new = {i: items for i, *_, items in windows.windows(rom)}[ids[0]]
        for n, item in enumerate(new):
            name = f"W{ids[0]:02X}.{n:02d}"
            if name in texts:
                font, words = clear if ids[0] == 0x20 else panel, iter(item)
                drawn = "".join(f"{{{c:04X} {next(words):04X}}}" if c in windows.NUMBER else font.get(c) or f"{{{c:04X}}}"
                                for c in words)
                assert drawn == SCRIPT[name]["en"], name
                seen += 1
            else:
                assert item == old[ids[0]][n], name
    assert seen == sum(i[0] == "W" for i in texts)
    load = rom.index(0xBF, 0x75F5, 0x7741)  # LDA Values,X in the settings code, then BMI
    assert rom[load + 4] == 0x30
    slot, seen = repack.picture_at(rom, load - 1), 0
    for code, settings in repack.unpack(R)["values"].items():
        for n, was in enumerate(settings):
            name, codes = f"V{code:04X}.{n}", [repack.w(rom, slot + 2 * k) for k in range(english.VALUE)] + [0xFFFF]
            end = codes.index(0xFFFF)
            assert set(codes[end:]) == {0xFFFF}, name
            if name in texts:
                assert "".join(panel.get(c, "?") for c in codes[:end]) == SCRIPT[name]["en"], name
            else:
                assert codes[:end] == was, name
            slot, seen = slot + 2 * english.VALUE, seen + 1
    assert seen == sum(i[0] == "V" for i in SCRIPT)
    codes = english.call_codes()
    letters = {english.call_word(ch, codes): ch for ch in [*codes, " "]}
    for i in range(battletext.COUNT):
        if f"C{i:02X}" in texts:
            at = battletext.BANK + repack.w(rom, battletext.TABLE + 2 * i)
            drawn = "".join(letters[repack.w(rom, at + 1 + 2 * k)] for k in range(rom[at]))
            assert drawn.strip() == (SCRIPT[f"C{i:02X}"]["en"].strip() if i not in english.ERASE else ""), f"C{i:02X}"
