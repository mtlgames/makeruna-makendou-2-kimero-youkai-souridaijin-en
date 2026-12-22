"""Story pass: one read-only review per changed chapter, with the review agent of docs/decisions.md.

    python -X utf8 tools/story_pass.py    chapters -> manifest -> reviews of chapters without a verdict -> gate

Reports: work/review/story_<chapter>.md; their Minors go to docs/polish.md. Exit 0 when every chapter is ok or fixed."""
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from skill import SKILL

ROOT = Path(__file__).resolve().parents[1]
STORY, POLISH = "work/qa/story", "docs/polish.md"
AGENT = "claude:claude-opus-5-6:high"
PROMPT = """Read docs/story-reviewer-brief.md and follow it for the chapter file {chapter}.
Read long files in parts (offset/limit). Also read docs/synopsis.md and glossary.md.
{{nl}} is a line break; messages have at most 5 lines of 188 px (about 30 letters), menus and calls are capitals with hard
limits (docs/boxes.tsv). Entries that fill a box step by step repeat the earlier English on purpose. The staff roll
(M88-M95) stays as the ROM spells it. Rulings already made: docs/decisions.md. A suggested fix must fit the limits. docs/polish.md lists what
was waived. A script reads your report: under a heading without findings write exactly "None", under Minor one list item
per finding and nothing else (no remarks on what is fine, no advice on running tools), and after `ok` or `issue` always the one-sentence reason."""


def run(*cmd, **kw):
    return subprocess.run([sys.executable, "-X", "utf8", *map(str, cmd)], cwd=ROOT, text=True, encoding="utf-8", **kw)


def gate(*args, **kw):
    return run(Path(SKILL) / "scripts" / "qa_gate.py", *args, **kw)


def review(chapter):
    report = f"work/review/story_{chapter.stem}.md"
    done = run(Path(SKILL) / "scripts" / "review_agent.py", AGENT, "--out", report,
               input=PROMPT.format(chapter=chapter.relative_to(ROOT).as_posix()), capture_output=True)
    if not done.returncode:
        done = gate("verdict", report, f"{STORY}/verdicts/{chapter.stem}.tsv", "--polish", POLISH, capture_output=True)
    return f"{chapter.stem}: exit {done.returncode} {(done.stdout + done.stderr).strip()[-300:]}"


if __name__ == "__main__":
    (ROOT / "work/review").mkdir(parents=True, exist_ok=True)
    (ROOT / STORY / "verdicts").mkdir(parents=True, exist_ok=True)
    run("tools/batches.py", "chapters", check=True)
    gate("init", f"{STORY}/manifest.tsv", f"{STORY}/chapters", "--glob", "*.txt", check=True)
    todo = gate("todo", f"{STORY}/manifest.tsv", f"{STORY}/verdicts", "--size", "1", capture_output=True).stdout
    chapters = [p for p in sorted((ROOT / STORY / "chapters").glob("*.txt")) if p.stem in todo]
    with ThreadPoolExecutor(4) as pool:
        print(*pool.map(review, chapters), sep="\n")
    sys.exit(gate("check", f"{STORY}/manifest.tsv", f"{STORY}/verdicts").returncode)
