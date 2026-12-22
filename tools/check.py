"""One-command check (pre-commit hook): the test files side by side, then the script's English once script/ exists."""
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
steps = [["-m", "pytest", "-q", "-p", "no:cacheprovider", f"tests/{t.name}"] for t in sorted((ROOT / "tests").glob("test_*.py"))]
if (ROOT / "script").is_dir():
    # shortcut: `check` lets lines without English pass; switch to `lint` when phase 6 (translate) is done
    steps.append(["tools/batches.py", "check"])
runs = [(cmd, subprocess.Popen([sys.executable, "-X", "utf8", *cmd], cwd=ROOT, text=True, encoding="utf-8",
                               stdout=subprocess.PIPE, stderr=subprocess.STDOUT)) for cmd in steps]
failed = []
for cmd, run in runs:
    print(run.communicate()[0].rstrip())
    if run.returncode:
        failed.append(" ".join(cmd))
if failed:
    sys.exit(f"check failed: {'; '.join(failed)}")
print("check ok")
