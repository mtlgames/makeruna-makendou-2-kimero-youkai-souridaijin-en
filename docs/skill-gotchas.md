# Skill gotchas

One line each: the reference file it belongs in, then the fact.

- setup.md: the template's `.gitignore` ignores `tools/emu-config/` although setup says to commit it; add `!tools/emu-config/`.
- setup.md: `setup_repo.py`'s `tools/skill.py` only prints the path; `status.json` checks run in cmd.exe (no `$(...)`), so add the "run a skill script" branch by hand (copied from the sibling repo).
- emulator-qa.md: a run that seems slow may be queueing for `emu.py`'s machine-wide slots (EMU_SLOTS, shared with other repos); the "waiting for a free emulator slot" line is on stdout, so redirecting to /dev/null hides it.
- emulator-qa.md: `L.save_state` from an exec hook saves on the next instruction, after that hook site: start a string viewer's state a few instructions before the read you override, or every reload misses the first override.
- emulator-qa.md: a viewer that logs "159 strings" can still draw the wrong ones (repeated ids, wrong font page, half a two-row string): read its sheet against the extracted text before trusting it.
- emulator-qa.md: a Mesen read callback on `snesPrgRom` takes file offsets, covers every mirror and also fires for DMA reads (pc = the DMA start code), so one hook proves free space; compare proof shots as well.
- pipeline.md §Extract: an unexplained control code can print text from a table nobody listed (config values here, 10 strings in bank 0): compare a screenshot of each window with its decoded string before calling the text list complete.
- pipeline.md §Extract: kana drawn as letter + dakuten code reads best composed: map the code to U+3099/U+309A and normalise NFC on decode, NFD on encode; it roundtrips.
