"""Unpack and repack with no edits gives the dump back; an edit moves its neighbours and nothing else changes."""
import copy
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
if not list((ROOT / "rom").glob("*.sfc")):
    pytest.skip("no ROM", allow_module_level=True)

import bps  # noqa: E402
import msgtext  # noqa: E402
import repack  # noqa: E402

R = msgtext.rom()
PARTS = repack.unpack(R)


def test_identity():
    out = repack.pack(R, PARTS)
    wrong = [i for i in range(len(R)) if out[i] != R[i]] if out != R else []
    assert len(out) == len(R) and not wrong, f"{len(wrong)} bytes differ, first at {wrong[0]:06X}"
    assert bps.snes_checksum(out)[0] == R


def test_edits_move_the_pointers():
    parts = copy.deepcopy(PARTS)
    parts["pictures"] = {0x0D8000: bytes(len(PARTS["pictures"][0x0D8000]))}  # one is enough, they never move
    text, codes = parts["messages"][1]
    parts["messages"][1] = (text.split("{nl}")[0], codes)  # drop a row: every later message moves up
    key = parts["windows"][8][4]
    header, items = parts["window_texts"][key]
    parts["window_texts"][key] = (header, [items[0][:-1]] + items[1:])
    parts["calls"][0] = (parts["calls"][0][0], parts["calls"][0][1][:-1])
    out = repack.pack(R, parts)
    again = repack.unpack(out)
    assert again["messages"] == parts["messages"]
    assert again["calls"] == parts["calls"]
    assert again["pictures"] == PARTS["pictures"] | parts["pictures"]
    assert [again["window_texts"][win[4]] for win in again["windows"]] == \
        [parts["window_texts"][win[4]] for win in parts["windows"]]
    assert msgtext.pointers(out) != msgtext.pointers(R)


def test_patch_copies_moved_data_whose_windows_start_inside_a_run():
    src = bytearray((i * 37 + i // 7 * 11) % 251 for i in range(512))
    for i in range(16, 512, 16):
        src[i - 1] = src[i + 1] = src[i]
    src = bytes(src)
    built = src + src[101:301]
    patch = bps.make(src, built)
    assert bps.apply(src, patch) == built and not bps.rom_data(src, patch)


def test_text_that_does_not_fit_is_refused():
    text, codes = PARTS["messages"][1]
    messages = [*PARTS["messages"][:1], (text + text[0], codes), *PARTS["messages"][2:]]
    with pytest.raises(ValueError, match="too many"):
        repack.pack(R, PARTS | {"messages": messages})
