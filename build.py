"""Build build/makendou2_en.sfc from the checked dump and script/ (tools/english.py). A line without English shows its id and
filler; --markers does that for every line and writes build/marker.sfc (docs/boxes.tsv is measured on it)."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.append(str(ROOT / "tools"))
import english  # noqa: E402
import extract  # noqa: E402
from check_rom import check  # noqa: E402
from msgtext import rom  # noqa: E402

if __name__ == "__main__":
    check()
    markers = "--markers" in sys.argv
    out = ROOT / "build" / ("marker.sfc" if markers else "makendou2_en.sfc")
    total = english.build(rom(), extract.load(), out, markers)
    print(f"built {out.relative_to(ROOT)}, checksum {total:04X}")
