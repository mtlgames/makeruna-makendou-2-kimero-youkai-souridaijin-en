"""The English signs: every row has art of its own size, and nothing but its tiles changes."""
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
if not list((ROOT / "rom").glob("*.sfc")):
    pytest.skip("no ROM", allow_module_level=True)

import gfx  # noqa: E402
import msgtext  # noqa: E402
import packtiles  # noqa: E402
import repack  # noqa: E402

LAYOUT, PICTURES = gfx.layout(), repack.unpack(msgtext.rom())["pictures"]


def test_every_row_is_drawn():
    assert set(LAYOUT) == {line.split("\t")[0] for line in (ROOT / "docs/re/graphics.tsv").read_text(encoding="utf-8").splitlines()[1:]}
    for name, row in LAYOUT.items():
        lines = gfx.art(name)
        assert [len(line) for line in lines] == [8 * len(row["cells"][0])] * 8 * len(row["cells"]), name
        assert set("".join(lines)) - {"."}, name


def test_the_build_shows_the_art():
    new = gfx.redraw(PICTURES)
    for name, row in LAYOUT.items():
        old, now = gfx.picture(PICTURES, row), gfx.picture(new, row)
        assert now == [[c if ch == "." else int(ch, 16) for c, ch in zip(*pair)] for pair in zip(old, gfx.art(name))], name
    assert new.keys() == PICTURES.keys() and all(len(new[at]) == len(PICTURES[at]) for at in new)
    drawn = {block for row in LAYOUT.values() for block in gfx.blocks(row)}
    assert all(new[at] == PICTURES[at] for at in PICTURES if at not in drawn)


def test_every_record_of_the_built_rom_finds_its_picture():
    """The game unpacks each picture from the address in its record, never from the start of the run it sits in."""
    data, new = msgtext.rom(), gfx.redraw(PICTURES)
    built = repack.pack(data, repack.unpack(data) | {"pictures": new})
    sizes = repack.picture_sizes(built)
    assert sizes == repack.picture_sizes(data) and {0x0D8000, 0x0D819B, 0x0D8328, 0x0D84EA} < set(sizes)
    for at, tiles in sizes.items():
        assert packtiles.unpack(built, at, tiles)[0] == new[at], f"picture {at:06X}"


def test_both_frames_of_the_crab_say_the_same():
    new = gfx.redraw(PICTURES)
    first, second = (gfx.picture(new, LAYOUT[name]) for name in ("kani", "kani2"))
    assert [row[24:104] for row in first[12:20]] == [row[24:104] for row in second[12:20]]
