# Status

Updated at the end of every session. Keep it to what the next session needs; history is in git.

- **Phase:** 2. Debug tool (phases 0 and 1 passed). Last build: copy of the dump (2026-12-23).
- **Done:** Phase 0: repo wired, emulator self-check passes. Phase 1: all text found and decoded (159 messages, 45 menu windows, 34 fight calls), fonts mapped (`tbl/jp.tbl`), packed graphics format cracked both ways, 13 pieces of Japanese drawn as graphics listed with ROM ranges (`docs/re/`). `tests/test_codecs.py` rebuilds the messages and all scene pictures byte for byte.
- **Next:** Phase 2: turn `tools/debug/survey.lua` into `tools/debug/warp.lua` and `scenes.tsv`. It already jumps to any cutscene (`SCENE=0..14`) and any fight (`STAGE=1..10`). Still to find: player and foe energy addresses (to win or lose a fight), the way to the continue screen, level-up lines, the ending and the "extra screen" (messages 96-9E).
- **Open bugs:** none.
- **Not verified:** keyboard input in the Mesen window (unattended run; scripted input works). Key map in `tools/emu-config/`: arrows, X/Z/S/A = A/B/X/Y, Q/W = L/R, Enter = Start, Right Shift = Select. Free space is a candidate list until a trap build tours the game (phase 3). The graphics survey was read by one agent only. The stage 4 board is only partly read (ends in 禁止).
- **Waiting on the user:** nothing blocking. Defaults the owner may overrule: title "Makeruna! Makendo 2" and the ROM's own foe spellings (D9); `glossary.md` proposals Mairiyagaran and Makka Dash.
