"""The recon codecs rebuild the dump's own bytes (needs the ROM; skipped without it)."""
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
if not list((ROOT / "rom").glob("*.sfc")):
    pytest.skip("no ROM", allow_module_level=True)

import msgtext  # noqa: E402
import packtiles  # noqa: E402
import scenescript  # noqa: E402

R = msgtext.rom()


def test_messages_roundtrip():
    pages, use = msgtext.load_pages(), scenescript.usage(R)
    for i, addr in enumerate(msgtext.pointers(R)):
        codes = msgtext.slot_maps(pages, use[i][1])
        text, used = msgtext.decode(R, msgtext.BANK + addr, codes)
        assert "{0" not in text, (i, text)
        again = msgtext.encode(text, codes)
        assert msgtext.decode(again, 0, codes)[0] == text, i
        assert again == R[msgtext.BANK + addr:msgtext.BANK + addr + used], i


@pytest.mark.parametrize("scene", range(scenescript.SCENES))
def test_packed_pictures_roundtrip(scene):
    for tiles, at, _ in scenescript.blocks(R, scene):
        raw, end = packtiles.unpack(R, at, tiles)
        assert packtiles.pack(raw) == R[at:end], f"{at:06X}"
