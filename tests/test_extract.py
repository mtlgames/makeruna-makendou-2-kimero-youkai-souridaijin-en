"""script/ holds all the text of the dump: its Japanese encodes back to the same bytes and covers every text range."""
import sys
from collections import Counter
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
if not list((ROOT / "rom").glob("*.sfc")):
    pytest.skip("no ROM", allow_module_level=True)

import battletext  # noqa: E402
import extract  # noqa: E402
import msgtext  # noqa: E402
import repack  # noqa: E402
import windows  # noqa: E402

R = msgtext.rom()
PARTS = repack.unpack(R)
SCRIPT = extract.load()
JAPANESE = {i: e | {"en": ""} for i, e in SCRIPT.items()}


def test_script_japanese_is_the_dumps():
    dumped = {e["id"]: e["jp"] for entries in extract.dump(R, PARTS).values() for e in entries}
    assert {i: e["jp"] for i, e in SCRIPT.items()} == dumped
    assert not [i for i, jp in dumped.items() if "■" in jp.strip("■") and not i.startswith("W")]


def test_roundtrip():
    # pictures are test_identity's job, and slow
    assert repack.pack(R, extract.apply(PARTS, JAPANESE) | {"pictures": {}}) == R


def test_english_replaces_only_its_line():
    script = JAPANESE | {"W08.00": JAPANESE["W08.00"] | {"en": "マッキー"}, "V8006.1": JAPANESE["V8006.1"] | {"en": "ひどい"}}
    again = repack.unpack(repack.pack(R, extract.apply(PARTS, script) | {"pictures": {}}))
    texts = {e["id"]: e["jp"] for entries in extract.dump(R, again).values() for e in entries}
    assert {i for i, e in SCRIPT.items() if texts[i] != e["jp"]} == {"W08.00", "V8006.1"}
    assert texts["W08.00"] == "マッキー" and texts["V8006.1"] == "ひどい"


def test_text_ranges_are_covered():
    """Every byte of the text ranges belongs to one string with a script id, or to a named leftover."""
    owners = Counter()

    def own(at, size):
        owners.update(range(at, at + size))

    use = repack.scenescript.usage(R)
    pages = msgtext.load_pages()
    addrs = msgtext.pointers(R)
    for i, addr in enumerate(addrs):
        assert f"M{i:02X}" in SCRIPT
        own(msgtext.BANK + addr, msgtext.decode(R, msgtext.BANK + addr, msgtext.slot_maps(pages, use[i][1]))[1])
    for i, stray in repack.STRAY.items():
        own(msgtext.BANK + addrs[i] - len(stray), len(stray))
    lists = extract.window_lists(PARTS)
    for key, (header, items) in PARTS["window_texts"].items():
        assert items is None or all(f"W{lists[key][0]:02X}.{n:02d}" in SCRIPT for n in range(len(items)))
        end = msgtext.BANK + key + 7 if items is None else windows.items_at(R, key)[1]
        own(msgtext.BANK + key, end - msgtext.BANK - key)
    for key, size in repack.UNUSED_WINDOWS.items():
        own(msgtext.BANK + key, size)
    for i, addr, size, _ in battletext.entries(R):
        assert f"C{i:02X}" in SCRIPT
        own(battletext.BANK + addr, size)
    for code, (at, count, size) in repack.VALUES.items():
        assert all(f"V{code:04X}.{n}" in SCRIPT for n in range(count))
        own(at, 2 * count * size)
    text = [at for lo, hi in repack.TEXT_RANGES for at in range(lo, hi)]
    assert not [f"{at:06X}" for at in text if owners[at] != 1]
    assert len(text) == len(owners)
