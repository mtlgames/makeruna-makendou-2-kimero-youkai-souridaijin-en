# Text

Four text systems, all in banks `$02` and `$05`, all 16-bit BG3 tile codes, no compression. File offset = `(bank & 7F) * 8000 + (addr - 8000)`.

| System | Table | Count | Tool |
|---|---|---|---|
| Message boxes (story, fight quotes, intro, ending, staff roll) | `$02:CB1F` | 159 | `tools/msgtext.py`, `docs/re/strings.tsv` |
| Menu windows | `$02:C000` | 45 | `tools/windows.py` |
| Fight names and judge's calls | `$85:8028` | 34 | `tools/battletext.py` |
| HUD, PUSH START, `©1995` | Latin already | | |

## Message boxes - verified

- Drawn by `$00:F2CA`: window text header byte +6 with bit 7 set means "show message `$07FD`"; `$00:F2F3` reads the pointer (16-bit, bank `$02`).
- Message = `[columns-1][rows-1]`, then per row `[length][00]` and `length` codes. `columns-1` is always 0. No control codes inside a message: line breaks are rows, and no variable text.
- A code is the first tile of a 16x16 2bpp glyph (tiles t, t+1 over t+16, t+17). Codes `0000-01FF` = first font page, `0200` up = kanji page, `0280` up = the second fighter's page in fights.
- **One story beat is several messages**: 41 repeats 40 with more rows, and so on. The box is redrawn with the longer text, so EN rows must stay in the same place from one to the next.
- Text bytes run `$02:CC5D`-`$02:F040` (9,188 bytes); the last message ends in `$02:F041`.
- Verified by: decoded text matches the screen (scenes 0, 1, 4, 7, 9, A, C, D, fight quotes), every glyph resolves in the font set its scene loads (`scenescript.py`), 0 unresolved of 159.
- 96-9E belong to the hidden extra mode (`engine.md`): 96 up before each fight, 9E ("Start to play again, Select to quit") after a loss. Drawn in window 2C. Verified on screen.

## Fonts - verified

- `tbl/jp.tbl` holds every page: `@page FILE_OFFSET`, 16x16 cells, 64 bytes a glyph, 8 glyphs a row.
- Kana page `080000` is shared. Kanji pages are per speaker (`c0`-`c9`, fighters) or per scene (`s1`-`s5`), 8 to 32 glyphs each; `intro` `0C5490` and `ending` `0C7290` are whole sets.
- **Font sets**: table `$00:98A9` (address) and `$00:97F9` (bank), an entry is `[bytes][VRAM word][ROM addr]` until 0; loaded by `$00:F006` with the set in `$07BB`. Scene to set: `$01:A75D`, indexed by `$0EAB`. `tools/fontset.py SET OUT.png` draws a set.
- English needs only one Latin page for all scenes, so the kanji pages' space (20 KB at `082000`-`087000`) comes free.

## Menu windows - verified

- Window table entry, 8 bytes: `[tilemap offset: 2][width][height][address: 2][text address: 2]`. The middle address (`C178`, `C168`) is probably the frame (guess). Text header, 8 bytes: start, column step, row step (words), `columns-1`, `rows-1`; then per item `[length][00]` and codes = 8x8 tile numbers.
- Codes `8000`-`8003` + operand word (not counted in the length) print a number from that WRAM address. `8004` / `8005` = dakuten / handakuten on the row above. `8006` / `8007` print the current difficulty / time (config screen, id 1C).
- Font: set 02, tiles from `0C3A00`. A-Z, 0-9 and lowercase stand-ins are there already.
- Windows 00-05, 2B: Latin debug menus (level debug, key config, sound test, animation test), reachable by a debug flag. Leave them.
- Windows 1F, 26, 27, 2A, 2C are message boxes: their text header stops at byte +6, so it is 7 bytes.
- Item lists run `$02:C198`-`$02:CB1F` back to back, 26 lists for 45 windows. Two more, `$02:C578` (140 bytes, fighter names) and `$02:C864` (64 bytes), are pointed at by nothing: `tools/repack.py` keeps them, drop them if room runs out.

## Fight names and calls - verified

- `$01:901A`: `$07B7` = id * 2, `$07B9` = position in the `$7F:0100` BG3 map. Pointer (16-bit, bank `$05`) at `$85:8028 + id * 2`.
- Entry = count byte, then map words (`+ $07BF`). Bit 7 of the count = 16x16 glyphs of 4 tiles in a row (t, t+1 over t+2, t+3), 0000 = blank.
- Names are already Latin: MAKENDO, MASOCCER, MAKKEY, MADONNA, GAREKKY, MARIRIN, MACHO, MAKENKA, MAKENRO, MAKENPO. They are the official spellings (glossary).
- 勝負！ (17) seen at the start of fight 1. Entry 0D and 21 are blanks the length of a name and a line.
- Glyphs: font set 00, `0C3C80`-`0C5340`. Only the used kanji are there, so English needs redrawn tiles in this set.

## Free space

Fill runs with a few stray bits (EPROM noise). Verified with `tools/trap.py` (2026-12-23): all ranges filled with `DB`, 109 warp scenes from a cold boot, no CPU or DMA read there and every proof shot unchanged. The scenes don't cover every fighter's moves; no long-address instruction in banks `$00`-`$07` points into the ranges.

| Range (file) | Bytes | Note |
|---|---|---|
| `017041`-`018000` (`$02:F041` up) | 4,031 | same bank as the message and window text |
| `01A340`-`01FFC0` (`$03`) | 23,680 | after the cutscene scripts |
| `02F000`-`02FF80` (`$05`) | 3,968 | same bank as the fight text |
| `1E2300`-`1E8000` | 23,808 | |
| `1E9240`-`200000` | 93,632 | biggest block |
| `1C5000`-`1C8000`, `1D3E00`-`1D8000`, `1DC860`-`1E0000` | 43,424 | more stray bits than the others: use last |
| past `200000` | up to 2 MiB | the ROM can grow to 4 MiB (LoROM, no SRAM) |
