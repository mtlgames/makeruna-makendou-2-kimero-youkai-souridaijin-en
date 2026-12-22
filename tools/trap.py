"""Prove the free space (docs/re/text.md): fill every candidate range with a trap byte, visit every warp scene, and fail
if anything reads there or a scene's last picture changes.

    trap.py            build build/trap.sfc, tour it (minutes: run it in the background), judge
    trap.py --judge    judge the last tour again

Compares with work/states/*.png, so regenerate those first when the game's own build changed. A tour only covers the
scenes it visits: tools/debug/scenes.tsv."""
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageChops

from msgtext import ROOT, rom

RANGES = [(0x017041, 0x018000), (0x01A340, 0x01FFC0), (0x02F000, 0x02FF80), (0x1C5000, 0x1C8000), (0x1D3E00, 0x1D8000),
          (0x1DC860, 0x1E0000), (0x1E2300, 0x1E8000), (0x1E9240, 0x200000)]
TRAP = 0xDB  # STP: code that lands here stops the machine
OUT, SHOTS = ROOT / "work" / "trap", ROOT / "work" / "states"
SCENES = ROOT / "tools" / "debug" / "scenes.tsv"


def tour():
    data = bytearray(rom())
    for a, b in RANGES:
        data[a:b] = bytes([TRAP]) * (b - a)
    path = ROOT / "build" / "trap.sfc"
    path.write_bytes(data)
    spans = " ".join(f"{a:06X}-{b:06X}" for a, b in RANGES)
    return subprocess.run([sys.executable, "-X", "utf8", "tools/skill.py", "scene_states.py", "regen", str(SCENES), "--rom",
                           str(path), "--warp", "tools/debug/warp.lua", "--out", str(OUT), "--jobs", "8",
                           "--var", f"TRAP='{spans}'"], cwd=ROOT).returncode


def judge():
    bad = 0
    names = [ln.split("\t")[0] for ln in SCENES.read_text(encoding="utf-8").splitlines() if ln and ln[0] != "#"]
    for name in names:
        log, shots = OUT / "_run" / name / "log.txt", [OUT / f"{name}.png", SHOTS / f"{name}.png"]
        found = [f"no {p.relative_to(ROOT)}" for p in (log, *shots) if not p.exists()]
        if not found:
            found = sorted({ln for ln in log.read_text(encoding="utf-8").splitlines() if ln.startswith("TRAP")})
            new, old = (Image.open(p).convert("RGB") for p in shots)
            if new.size != old.size or ImageChops.difference(new, old).getbbox():
                found.append("picture differs")
        bad += bool(found)
        for line in found:
            print(f"{name}: {line}")
    print(f"{len(names)} scenes, {bad} with a hit or a changed picture")
    return bad


if __name__ == "__main__":
    failed = 0 if "--judge" in sys.argv else tour()
    sys.exit(1 if judge() or failed else 0)
