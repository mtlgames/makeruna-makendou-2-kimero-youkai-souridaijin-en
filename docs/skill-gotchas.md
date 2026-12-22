# Skill gotchas

One line each: the reference file it belongs in, then the fact.

- setup.md: the template's `.gitignore` ignores `tools/emu-config/` although setup says to commit it; add `!tools/emu-config/`.
- setup.md: `setup_repo.py`'s `tools/skill.py` only prints the path; `status.json` checks run in cmd.exe (no `$(...)`), so add the "run a skill script" branch by hand (copied from the sibling repo).
