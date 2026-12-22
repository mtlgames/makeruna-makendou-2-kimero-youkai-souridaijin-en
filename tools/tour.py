"""QA tour: every scene of tools/debug/scenes.tsv, every string and the long sequences, as sheets for the reviewers.

    python -X utf8 tools/tour.py          English build: work/states -> work/qa/tour, work/qa/strings.tsv
    python -X utf8 tools/tour.py --jp     the original ROM: work/states_jp -> work/qa/tour_jp (once)
    story attract ..                      only these sequences (names in FLOWS) again
    --resume                              keep the scenes that ran on this build already
    --sheets                              only make the sheets again from the last runs
    --check                               only the machine checks on the last runs: centred lines, text coverage
Then `qa_gate.py init`, `todo` and `vqa.py` (docs/status.md). Exit 1 if a scene, a sequence or a check fails."""
import shutil
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor

import battletext
import english
import extract
import msgtext
import repack
import windows
from msgtext import BANK, ROOT

SKILL = [sys.executable, "-X", "utf8", str(ROOT / "tools" / "skill.py")]
STRINGS = "work/qa/strings.tsv"
CENTRED = {"ippon": 104, "draw": 104, "perfect": 104, "pause": 104, "vs_join": 104, "vs_tally": 72}  # scene: y of its call
VIEWERS = ("messages", "intro", "ending_text", "staff", "windows", "calls")
# Sequences at the game's own pace, run by warp.lua: name -> scene that ends it, options. PAGES shoots every box and call.
FLOWS = {
    "story": ("story", ["--var", "PAGES=1", "--frames", 60000]),
    "extra": ("extra_run", ["--var", "PAGES=1", "--frames", 40000]),
    "opening": ("tenasure", ["--var", "HOLD=600", "--var", "PAGES=1", "--frames", 12000]),
    "the_end": ("oshimai", ["--var", "HOLD=600", "--var", "PAGES=1", "--frames", 6000]),
    "lose": ("continue_no", ["--var", "HOLD=1200", "--shot-every", 20, "--frames", 9000]),
    "draws": ("round3", ["--var", "HOLD=2400", "--var", "PAGES=1", "--frames", 9000]),
    "versus": ("vs_win", ["--var", "HOLD=900", "--shot-every", 20, "--frames", 9000]),
    "attract": (None, ["--frames", 6000, "--shot-every", 40]),
}


def run(cmd, log=None):
    with open(log or ROOT / "work/qa/tour.log", "w", encoding="utf-8") as f:
        return subprocess.run([str(c) for c in cmd], cwd=ROOT, stdout=f, stderr=subprocess.STDOUT).returncode


def flow(name, rom, runs, cover):
    scene, options = FLOWS[name]
    where = runs / f"flow_{name}"
    shutil.rmtree(where, ignore_errors=True)
    warp = ["--script", "tools/debug/warp.lua", "--var", f"SCENE='{scene}'", *cover] if scene else []
    code = run([*SKILL, "emu.py", rom, "--out", where, *warp, *options, "--timeout", 3000], runs.parent / f"flow_{name}.log")
    if scene and not code:
        code = "REACHED" not in (where / "log.txt").read_text(encoding="utf-8")
    return code


def string_addresses(rom):
    """{id: file offset of the first byte the game reads} by the tables of the built ROM, for all but the two blank messages."""
    pointers = msgtext.pointers(rom)
    found = {f"M{i:02X}": BANK + pointers[i] if i in english.STAFF else english.SHEETS + english.SHEET * i
             for i in range(msgtext.COUNT) if i not in english.BLANK}
    text_of = {i: text for i, _, _, _, text, _ in windows.windows(rom)}
    for ids in extract.window_lists(repack.unpack(msgtext.rom())).values():
        at = BANK + text_of[ids[0]] + 8
        for n, words in enumerate(windows.items_at(rom, text_of[ids[0]])[0]):
            found[f"W{ids[0]:02X}.{n:02d}"] = at
            at += 2 + 2 * len(words)
    load = rom.index(0xBF, 0x75F5, 0x7741)  # LDA Values,X in asm/text.asm
    slot = repack.picture_at(rom, load - 1)
    for code, settings in repack.unpack(msgtext.rom())["values"].items():
        for n in range(len(settings)):
            found[f"V{code:04X}.{n}"], slot = slot, slot + 2 * english.VALUE
    for i in range(battletext.COUNT):
        found[f"C{i:02X}"] = battletext.BANK + repack.w(rom, battletext.TABLE + 2 * i)
    assert set(found) == set(extract.load()) - {f"M{i:02X}" for i in english.BLANK}
    assert len(set(found.values())) == len(found)
    return found


def sheets(states, out):
    shutil.rmtree(out, ignore_errors=True)
    out.mkdir(parents=True)
    for shot in states.glob("*.png"):
        if shot.stem not in VIEWERS:
            shutil.copy(shot, out)
    for scene in VIEWERS:
        for shot in (states / "_run" / scene).glob("*_*.png"):
            shutil.copy(shot, out)
    if "_jp" in out.name:  # a pair of sequence sheets is too wide to read
        return

    def sheet(name):  # shots that differ, 2x, so each letter can be read
        return run([*SKILL, "sheet.py", states / "_run" / f"flow_{name}", "--zoom", 2, "--cols", 3, "--max", 9, "--changed", "0.004",
                    "--out", out / f"flow_{name}.png"], states / f"sheet_{name}.log")

    with ThreadPoolExecutor(6) as pool:
        assert not any(pool.map(sheet, FLOWS))


def problems(states):
    """The machine checks on the last tour: fight calls centred, every string shown."""
    # the letters' white is in no background; an odd number of letters is up to 9 px off, as calls stand on 8 px columns
    found = [f"{scene} off centre" for scene, y in CENTRED.items()
             if run([*SKILL, "inkbox.py", states / f"{scene}.png", f"0,{y},256,16", "--ink", "222,247,247", "--diff", 0, "--tol", 10],
                    states / f"centred_{scene}.log")]
    if subprocess.run([*SKILL, "textcover.py", str(states / "_run"), str(ROOT / STRINGS)], cwd=ROOT).returncode:
        found.append("text coverage")
    return found


if __name__ == "__main__":
    if "--check" in sys.argv:
        sys.exit(", ".join(problems(ROOT / "work/states")) or 0)
    jp = "_jp" if "--jp" in sys.argv else ""
    rom = next((ROOT / "rom").glob("*.sfc")) if jp else ROOT / "build/makendou2_en.sfc"
    states, out = ROOT / f"work/states{jp}", ROOT / f"work/qa/tour{jp}"
    cover = [] if jp else ["--var", f"COVER='{STRINGS}'"]
    (states / "_run").mkdir(parents=True, exist_ok=True)
    out.parent.mkdir(parents=True, exist_ok=True)
    if not jp:
        lines = [f"{i}\t{a:06X}\n" for i, a in string_addresses(rom.read_bytes()).items()]
        (ROOT / STRINGS).write_text("".join(lines), encoding="utf-8", newline="\n")
    failed, named = [], [a for a in sys.argv[1:] if not a.startswith("--")]
    if "--sheets" not in sys.argv:
        names = named or ([] if jp else list(FLOWS))
        with ThreadPoolExecutor(len(FLOWS) + 1) as pool:  # emu.py itself limits how many emulators run at once
            flows = [pool.submit(flow, name, rom, states / "_run", cover) for name in names]
            if not named:
                resume = ["--resume"] if "--resume" in sys.argv else []
                if run([*SKILL, "scene_states.py", "regen", "tools/debug/scenes.tsv", "--rom", rom, "--warp",
                        "tools/debug/warp.lua", "--out", states, "--jobs", 8, *resume, *cover], states / "scenes.log"):
                    failed.append("scenes")
            failed += [name for name, job in zip(names, flows) if job.result()]
    sheets(states, out)
    failed += [] if jp else problems(states)
    print(f"{len(list(out.glob('*.png')))} sheets in {out.relative_to(ROOT)}; logs in {states.relative_to(ROOT)}")
    sys.exit(f"failed: {', '.join(failed)}" if failed else 0)
