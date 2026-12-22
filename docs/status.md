# Status

Updated at the end of every session. Keep it to what the next session needs; history is in git.

- **Phase:** 6. Translate (phases 0-5 passed). Last build: marker ROM, no English yet (2026-12-23).
- **Done:** Phase 0: repo wired. Phase 1: text, fonts, packed graphics and 13 pieces of Japanese drawn as graphics mapped (`docs/re/`). Phase 2: `tools/debug/warp.lua` reaches 109 scenes from a cold boot (`tools/debug/scenes.tsv`), string viewers included. Phase 3: identity build (`tools/repack.py`). Phase 4: all 330 strings in `script/*.json`. Phase 5: English engine (`tools/english.py`, `asm/text.asm`; how it works: `docs/re/text.md` §English engine), every box measured (`docs/boxes.tsv`, `tools/widthgate.py`), all 109 scenes toured on the marker build.
- **Next:** Phase 6. Its check is `batches.py lint` (`check` passes with no English at all). The staff list M88-M95 stays as it is (`STAFF` in `tools/english.py`; lint doesn't ask for it). Shot sheets of every box: `docs/boxes/`. Add `speaker` to the story scenes from the scene shots (`--var PAGES=1` gives one shot a message box), split batches (`tools/batches.py split`: limits are shown per line), translate, review. Redraw the graphics rows of `docs/re/graphics.md`. `tools/check.py` runs `batches.py check`, not `lint`, until every line has English.
- **For the translators:**
  - Messages: 5 lines of 188 px (about 32 letters), ASCII. Menus and calls: capitals, digits and `! - . ' / ? : &`.
  - Beats that fill up (`dup`): the earlier message must be the start of the later one, broken into the same lines.
  - Read each entry's `notes`: calls 12, 19, 1F, 20 and the config summary (window 1C) have special rules. Call 1F's `jp` is not what the screen shows.
  - `HONORIFICS` in `tools/batches.py` is empty: a plain さん rule would also hit おじさん, オカマさん, 妖怪さん.
- **Limits:** a picture must fit its old slot (`repack.py` raises an error; it can move, its records hold full addresses). The versus streak label is three letters in code: WIN.
- **Open bugs:** none.
- **Speed:** a tour of all 109 scenes takes about 10 minutes, more when other projects use the 8 emulator slots. Run it in the background; `--resume` redoes only scenes older than the ROM (it does not notice edits to `warp.lua`). For a few scenes give `scene_states.py regen` a TSV with just their lines.
- **Viewer limits:** `messages` draws scene text over the extra mode's picture. The warp tool compares each message's tiles in video memory with the ROM and doesn't land on a mismatch (`BAD SHEET` in the run's `log.txt`).
- **Not verified:** keyboard input in the Mesen window (unattended run; scripted input works). Key map in `tools/emu-config/`: arrows, X/Z/S/A = A/B/X/Y, Q/W = L/R, Enter = Start, Right Shift = Select. The title-screen button codes for the hidden modes were read from the code, not typed in. Player 2's lists were seen in the window viewer, not opened by a second pad. No real console or flash cart tried with the 4 MiB ROM. The stage 4 board is a likely reading (絶対立入禁止).
- **Waiting on the user:** nothing blocking. Defaults the owner may overrule: title "Makeruna! Makendo 2" and the ROM's own foe spellings (D9); capitals in menus and game 1's font in the boxes (D10); `glossary.md` proposals Mairiyagaran and Makka Dash.
