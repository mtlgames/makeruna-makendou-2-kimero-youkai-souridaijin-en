# Reverse-engineering notes

Every finding is marked **verified** (and how) or **guess** (and why). Promote a guess before code depends on it. Addresses are for the dump in `rom.sha1`.

No earlier translation, disassembly or notes for this game were found (web search, 2026-12-23). The PlayStation version (1995) is a separate port, not a source for this one.

| File | Covers | State |
|---|---|---|
| `engine.md` | boot flow, story order, cutscene scripts, quote tables, fight state, menus, hidden modes, video layout | verified |
| `text.md` | message boxes, menu windows, settings, fight calls, script file format, fonts, free space | verified |
| `graphics.md`, `graphics.tsv` | packed tile format, block pointers, list of Japanese drawn as graphics | verified; stage 4 board only partly read |
| `strings.tsv` | all 159 messages with font set, place and text | made by `tools/scenescript.py --tsv`; don't edit |

English: `tools/english.py` draws and places it, `asm/text.asm` holds the code hooks (`text.md` §English engine), `tests/test_english.py` checks both.

Repack: `tools/repack.py` takes all text and packed pictures out and puts them back (in between, `tools/extract.py` swaps in the text of `script/`); `tools/trap.py` proves the free space.

Tools: `msgtext.py`, `windows.py`, `battletext.py`, `scenescript.py`, `textscan.py` (text); `fontset.py`, `fontsheet.py` (fonts); `packtiles.py`, `packscan.py`, `findtiles.py` (graphics); `da65.py` (disassembly).
