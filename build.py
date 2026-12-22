"""Build build/makendou2_en.sfc from the checked dump: take text and pictures out, put them back, fix the checksum.
No edits yet (phase 3), so the output equals the dump."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.append(str(ROOT / "tools"))
import bps  # noqa: E402
import repack  # noqa: E402
from check_rom import check  # noqa: E402
from msgtext import rom  # noqa: E402

OUT = ROOT / "build" / "makendou2_en.sfc"

if __name__ == "__main__":
    check()
    data = rom()
    built, total = bps.snes_checksum(repack.pack(data, repack.unpack(data)))
    OUT.parent.mkdir(exist_ok=True)
    OUT.write_bytes(built)
    print(f"built {OUT.relative_to(ROOT)}, checksum {total:04X}{', identical to the dump' if built == data else ''}")
