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
    drawn = {row["block"] for row in LAYOUT.values()}
    assert all(new[at] == PICTURES[at] for at in PICTURES if at not in drawn)
