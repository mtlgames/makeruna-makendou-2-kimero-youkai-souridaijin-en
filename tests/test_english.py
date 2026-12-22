"""The marker build: every message shows its own sheet, every line fits, hooks sit on the code they replace."""
import re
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
import fonts  # noqa: E402
import msgtext  # noqa: E402
import repack  # noqa: E402
import windows  # noqa: E402

R = msgtext.rom()
SCRIPT = extract.load()
TEXTS = english.english(SCRIPT, markers=True)


@pytest.fixture(scope="module")
def rom(tmp_path_factory):
    out = tmp_path_factory.mktemp("build") / "marker.sfc"
    english.build(R, SCRIPT, out, markers=True)
    return out.read_bytes()


def test_messages(rom):
    assert len(rom) == english.SIZE and rom[0x7FD7] == 0x0C
    shared = msgtext.encode(english.cells(), {})
    old, new = msgtext.pointers(R), msgtext.pointers(rom)
    for i in range(msgtext.COUNT):
        at, was = msgtext.BANK + new[i], msgtext.BANK + old[i]
        if i in english.STAFF or i in english.BLANK:  # not one letter changed
            size = msgtext.decode(R, was, {})[1]
            assert rom[at:at + size] == R[was:was + size], f"{i:02X}"
        else:
            assert rom[at:at + len(shared)] == shared, f"{i:02X}"
            assert any(rom[english.SHEETS + english.SHEET * i:][:english.SHEET]), f"{i:02X}"


def test_sheet_puts_a_letter_where_the_cells_show_it():
    lines = ["", "", "I"]  # third row, first cell: glyph 24 of the sheet = sheet row 3, column 0
    tiles, blank = english.sheet(lines, True), english.sheet([], True)
    changed = {i // 16 for i in range(len(tiles)) if tiles[i] != blank[i]}
    assert changed and changed <= {3 * 32, 3 * 32 + 1, 3 * 32 + 16, 3 * 32 + 17}


def test_outline():
    assert english.outline([0b000, 0b100, 0b000, 0b000]) == [0b1110, 0b1010, 0b1110, 0]


def test_no_japanese_is_left_out():
    assert not [i for i, entry in SCRIPT.items() if not english.latin(entry) and i not in TEXTS]


def test_markers_fill_their_boxes():
    for i, text in TEXTS.items():
        assert not english.problems(SCRIPT[i], text, dict.fromkeys(english.VALUE_CODES, english.VALUE)), i
    assert min(max(map(fonts.width, t.split("{nl}"))) for i, t in TEXTS.items() if i[0] == "M") > english.LINE - 40


def test_a_box_that_fills_up_keeps_its_first_lines():
    wrong = [i for i, entry in SCRIPT.items() if entry.get("dup") and not SCRIPT[entry["dup"]]["en"].startswith(entry["en"])]
    assert not wrong


def test_problems():
    box, menu, call = SCRIPT["M11"], SCRIPT["W16.00"], SCRIPT["C17"]
    assert not english.problems(box, "Listen to{nl}what I say!")
    assert "too wide" in english.problems(box, "W" * 40)[0]
    assert "6 lines" in english.problems(box, "a{nl}" * 5 + "a")[0]
    assert "no letter" in english.problems(box, "é")[0]
    assert "no letter" in english.problems(menu, "Difficulty")[0]
    assert "room for 10" in english.problems(menu, "DIFFICULTY!")[0]
    assert not english.problems(menu, "DIFFICULTY") and not english.problems(call, "FIGHT!")
    assert "room for 13" in english.problems(SCRIPT["W1C.00"], "LEVEL {8006}", {0x8006: 8, 0x8007: 0, 0x8008: 0})[0]


def test_windows_stay_on_screen_and_apart(rom):
    for i, pos, width, height, _, _ in windows.windows(rom):
        if i in english.LAYOUT:
            row, column = divmod(pos // 2, 32)
            assert 1 <= column and column + width + 1 <= 30 and row + height + 1 <= 27, f"{i:02X}"
    for one, two in ((0x06, 0x07), (0x08, 0x09), (0x0A, 0x0B), (0x0C, 0x0D), (0x0E, 0x0F), (0x14, 0x15), (0x21, 0x22),
                     (0x23, 0x24), (0x28, 0x29)):
        assert english.LAYOUT[one][1] + english.LAYOUT[one][2] + 1 <= 15 and english.LAYOUT[two][1] >= 16
    for first, (column, _, letters) in english.LISTS.items():
        assert column + letters <= english.LAYOUT[first][2], f"{first:02X}"


def test_menu_text_survives(rom):
    font = {code: ch for ch, code in english.panel_codes().items()}
    lists = {i: items for i, *_, items in windows.windows(rom)}
    assert "".join(font[c] for c in lists[0x16][0]) == TEXTS["W16.00"]
    assert lists[0x1C][2][-2:] == [0x8002, 0x0000]
    assert lists[0x12] == {i: items for i, *_, items in windows.windows(R)}[0x12]  # Latin already


def test_calls(rom):
    assert [e[3] for e in battletext.entries(R)][:10] == [e[3] for e in battletext.entries(rom)][:10]
    codes = english.call_codes()
    assert len({*codes.values(), *(c + 2 for c in codes.values())}) == 2 * len(codes)
    at = battletext.BANK + repack.w(rom, battletext.TABLE + 2 * 0x17)
    words = [repack.w(rom, at + 1 + 2 * k) for k in range(rom[at])]
    assert words == [english.call_word(c, codes) for c in TEXTS["C17"]]
    short = english.apply(repack.unpack(R), TEXTS | {"C17": "FIGHT!", "C19": "LEVEL"}, SCRIPT)["calls"]
    assert [bool(word) for word in short[0x17][1]] == [False] * 2 + [True] * 6 + [False] * 2
    assert [bool(word) for word in short[0x19][1]] == [False] * 10 + [True] * 5


def test_hooks_replace_what_the_comments_say():
    """`lda #new ; ..., was $old` in asm/text.asm: the dump has LDA #old there (the last two digits for an 8-bit one)."""
    checked, org = 0, None
    for line in (ROOT / "asm" / "text.asm").read_text(encoding="utf-8").splitlines():
        if m := re.match(r"org \$(\w{6})", line):
            org = (int(m[1], 16) >> 16) * 0x8000 + (int(m[1], 16) & 0x7FFF)
        elif org and (m := re.match(r"\tlda #\$(\w+)\s*;.*was \$(\w+)", line)):
            assert len(m[1]) == len(m[2]) and R[org] == 0xA9
            assert R[org + 1:org + 1 + len(m[2]) // 2] == bytes.fromhex(m[2])[::-1], line
            checked, org = checked + 1, None
    assert checked >= 15
    assert R[0x7080:0x7085] == bytes.fromhex("080b8be230")  # PHP PHD PHB SEP #$30 at $00:F080
    assert [repack.w(R, 0x742B + 2 * n) for n in range(3)] == [0xF5F5, 0xF692, 0xF6F1]
    assert R[0x7741:0x7750] == b"\xff" * 15  # the settings code ends before the bank's free tail
