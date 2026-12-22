# Status

Updated at the end of every session. Keep it to what the next session needs; history is in git.

- **Phase:** 3. Identity build (phases 0, 1 and 2 passed). Last build: copy of the dump (2026-12-23).
- **Done:** Phase 0: repo wired, emulator self-check passes. Phase 1: all text found and decoded (159 messages, 45 menu windows, 34 fight calls), fonts mapped (`tbl/jp.tbl`), packed graphics format cracked both ways, 13 pieces of Japanese drawn as graphics listed with ROM ranges (`docs/re/`). `tests/test_codecs.py` rebuilds the messages and all scene pictures byte for byte. Phase 2: `tools/debug/warp.lua` reaches 109 scenes from a cold boot (`tools/debug/scenes.tsv`: every cutscene, fight, quote, judge's call, menu, continue, ending, the hidden modes, every sign), each with a state and proof shot in `work/states/`. String viewers: scenes `messages`, `intro`, `ending_text`, `staff`, `windows`, `calls`.
- **Next:** Phase 3: unpack and repack with no edits, byte-identical, as a test. The build is still a plain copy. Also run the free-space trap build there (`docs/re/text.md` has the candidate list).
- **Open bugs:** none.
- **Speed:** the phase 2 check boots 109 scenes; it takes about 10 minutes because `emu.py` shares 8 emulator slots with the other projects on this PC. Run it in the background; `--resume` redoes only scenes older than the ROM (it does not notice edits to `warp.lua`).
- **Viewer limits:** `messages` draws scene text over the extra mode's picture, in the scene's own box and font. The viewers find fonts through the original font-set tables (`$00:98A9`) and the ids in `docs/re/strings.tsv`: if phase 5 moves either, update `load_font` in `warp.lua`.
- **Not verified:** keyboard input in the Mesen window (unattended run; scripted input works). Key map in `tools/emu-config/`: arrows, X/Z/S/A = A/B/X/Y, Q/W = L/R, Enter = Start, Right Shift = Select. The title-screen button codes for the hidden modes were read from the code, not typed in. The graphics survey was read by one agent only. The stage 4 board is a likely reading (絶対立入禁止).
- **Waiting on the user:** nothing blocking. Defaults the owner may overrule: title "Makeruna! Makendo 2" and the ROM's own foe spellings (D9); `glossary.md` proposals Mairiyagaran and Makka Dash.
