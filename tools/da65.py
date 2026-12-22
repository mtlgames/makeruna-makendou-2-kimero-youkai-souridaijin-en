"""Compact disassembly for reading: da65.py ADDR COUNT [ADDR COUNT ..] (hex addr, decimal count; add m8/x8 after a count)."""
import glob
import os
import re
import subprocess
import sys

from skill import SCRIPTS

ROM = glob.glob("rom/*.sfc")[0]
args = sys.argv[1:]
while args:
    addr, count, *args = args
    cmd = [sys.executable, "-X", "utf8", os.path.join(SCRIPTS, "dis65816.py"), ROM, addr, count]
    while args and args[0] in ("m8", "x8"):
        cmd.append("--" + args.pop(0))
    text = subprocess.run(cmd, capture_output=True, encoding="utf-8", check=True).stdout
    out = [re.sub(r"^\w\w:(\w{4})  \w{6}  .{13}", r"\1 ", ln).split("  ;")[0].strip() for ln in text.splitlines()]
    print(f"[{addr}] " + " | ".join(out))
