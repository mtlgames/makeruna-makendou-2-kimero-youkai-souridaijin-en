# Skill gotchas

One line each: the reference file it belongs in, then the fact.

- setup.md: the template's `.gitignore` ignores `tools/emu-config/` although setup says to commit it; add `!tools/emu-config/`.
- setup.md: `setup_repo.py`'s `tools/skill.py` only prints the path; `status.json` checks run in cmd.exe (no `$(...)`), so add the "run a skill script" branch by hand (copied from the sibling repo).
- emulator-qa.md: a run that seems slow may be queueing for `emu.py`'s machine-wide slots (EMU_SLOTS, shared with other repos); the "waiting for a free emulator slot" line is on stdout, so redirecting to /dev/null hides it.
- emulator-qa.md: `L.save_state` from an exec hook saves on the next instruction, after that hook site: start a string viewer's state a few instructions before the read you override, or every reload misses the first override.
- emulator-qa.md: a viewer that logs "159 strings" can still draw the wrong ones (repeated ids, wrong font page, half a two-row string): read its sheet against the extracted text before trusting it.
- emulator-qa.md: a Mesen read callback on `snesPrgRom` takes file offsets, covers every mirror and also fires for DMA reads (pc = the DMA start code), so one hook proves free space; compare proof shots as well.
- pipeline.md §Extract: an unexplained control code can print text from a table nobody listed (config values here, 10 strings in bank 0): compare a screenshot of each window with its decoded string before calling the text list complete.
- pipeline.md §Marker: when no message holds a variable, draw each one as a ready-made tile sheet at build time and only send it by DMA (4 KB a message, ROM grown to 4 MiB): no VWF code, any font, a width check with the real glyphs.
- platform-snes.md §Engine patching: a DMA channel no DMA code uses can still be an HDMA channel in one scene: also search the writes to `$43x0`/`$43x1` with X as index and the bits ORed into the `$420C` shadow. Only one scene of 109 showed it.
- emulator-qa.md §Debug tool: let the warp script compare each message's tiles in video memory with the ROM and refuse to land on a mismatch: a half-sent sheet then fails the scene list instead of waiting for someone to read the shot.
- pipeline.md §Recon: a font set used by one mode only can put other letters into the same tiles: decode each string with the font set of the screen that shows it (call 1F read 魔剣時間, versus fights show ＲＵＳＨ合計).
- platform-snes.md §Assemblers: asar sizes `lda #!DEFINE` by the digits of the value (`10`, `$C0` give 8 bits, even after `rep #$30`): write `lda.w #!DEFINE`.
- pipeline.md §Extract: kana drawn as letter + dakuten code reads best composed: map the code to U+3099/U+309A and normalise NFC on decode, NFD on encode; it roundtrips.
- graphics.md §Edit and re-import: a sign on an animated background can have a second tilemap frame with its own tiles: dump video memory every few frames for some seconds, not once, before writing the layout.
- pipeline.md §Checks: assembling the hooks onto an all-00 / all-FF image needs asar's `--no-title-check`, else it refuses the ROM because of its title.
- pipeline.md §Checks: "no jump into a hook" needs no disassembler: read every byte of the bank as a jump, list the few hits (11 here, all operands, data or dead code) with a reason each, and fail on any new one.
- graphics.md §Edit and re-import: a run of packed tiles can be several pictures: search the ROM for pointers to every tile start inside it, log the unpacker source addresses at run time, and test the built ROM from those addresses.
- pipeline.md §Release: run `jp_left.py` on the untouched dump first: with a paged table (16-bit tile codes, one meaning per font set) it reports 0 runs there too, so its 0 on the build means nothing. Search the build for each original row's bytes instead (`tools/leftover.py`), each found in the dump first.
- scripts/bps.py: `make` stepped over whole runs of equal bytes (`k = r`), so a moved block whose lookup windows all start inside a short run was carried in the patch and its own audit refused it ("patch carries original ROM data"). Step one byte (`tools/bps.py`, test in `tests/test_identity.py`).
- pipeline.md §Release: `release.py` refuses to run when the version's zip exists, so the `status.json` check needs `--force` to be repeatable.
- pipeline.md §Release: the template's `.gitignore` line `release/` also hides `docs/release/` (the zip's README): write `/release/`.
- human-qa.md §Start a session: `--strings` alone takes SNES CPU addresses; a `strings.tsv` of file offsets needs a `--hook` on the PRG ROM memory type (`tools/debug/textlog.lua`).
- pipeline.md §Publish: `gh release create` right after `gh repo edit --visibility public` got a 404 on the asset upload and left a draft without files. Finish it with `gh release upload` and `gh release edit --draft=false`.
