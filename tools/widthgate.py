"""Width gate: export script/ as the skill's boxes.py wants it and run that over docs/boxes.tsv.

    python -X utf8 tools/widthgate.py      exit 1: a box without a measured shot or with another limit than the build uses,
                                           or English the build would refuse"""
import subprocess
import sys

import english
from batches import docs, setting_widths, width_problems
from msgtext import ROOT

BOXES = ROOT / "docs" / "boxes.tsv"


def boxes():
    """{group: limit in docs/boxes.tsv}"""
    rows = [line.split("\t") for line in BOXES.read_text(encoding="utf-8").splitlines() if line and line[0] != "#"]
    return {row[0]: int(row[2]) for row in rows}


def group(entry):
    """The box of an entry; a call has its own place on the screen, so each is a box."""
    return entry["id"] if entry["box"] == "call" else entry["box"]


if __name__ == "__main__":
    out, bad, measured = ["# id\tgroup\tjp\ten"], [], boxes()
    for _, _, entries in docs():
        for e in entries:
            most = english.LINE if e["id"][0] == "M" and e["box"] != "win2A" else english.limit(e)
            if most is None:  # already Latin, or a blank: not touched
                continue
            if measured.get(group(e), most) != most:
                bad.append(f"{e['id']}: docs/boxes.tsv says {measured[group(e)]}, tools/english.py {most}")
            if e["en"]:
                bad += [f"{e['id']}: {p}" for p in width_problems(e, e["en"])]
            # numbers and settings at their widest; no JP, the boxes are new
            text = "X" * english.menu_width(e["en"], setting_widths()) if e["id"][0] == "W" else e["en"].replace("{nl}", "\\n")
            out.append("\t".join([e["id"], group(e), "", text]))
    path = ROOT / "build" / "boxes_text.tsv"
    path.parent.mkdir(exist_ok=True)
    path.write_text("\n".join(out) + "\n", encoding="utf-8", newline="\n")
    print("\n".join(bad))
    gate = subprocess.run([sys.executable, "-X", "utf8", ROOT / "tools" / "skill.py", "boxes.py", path, BOXES, "--root", ROOT])
    sys.exit(gate.returncode or bool(bad))
