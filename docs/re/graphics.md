# Graphics text

## Formats - verified

- **Packed 4bpp tiles** (unpacker `$00:8788`, called as `JSL $00:8033` with `$0E00` = tile count, `$0E02` = source, `$0E05` = WRAM target). Per tile: 4 bytes = the 8 pixels of row 0, low nibble first; then for rows 1-7 a mask byte and one nibble per set bit (padded to a byte), a clear bit repeats row 0. `tools/packtiles.py` packs and unpacks, byte-exact on every block of all 15 scenes.
- **Block pointers**: `$05:923A`, 5 bytes each `[count][24-bit address]`: 0-9 fight stages, A title logo, B-C others. Scenes: `$03:8000` (`tools/scenescript.py` lists them). Both hold full 24-bit addresses, so a block that grows can move to free space.
- **Versus plates**: upload records `[tiles: 2][VRAM: 2][address: 3]` at file `11931`, `11938`, `11943`, `1194A` cut the run at `0D8000` into four pictures of 14 tiles (`0D8000`, `0D819B`, `0D8328`, `0D84EA`; the last two are the continue screen's countdown). Each must stay at its address, so each has its own slot (`repack.PLATE_RECORDS`). `warp.lua` with `PICTURES=1` logs every address the game unpacks from; in all 109 scenes no other one points into the middle of a picture.
- `tools/packscan.py OUTDIR` finds and unpacks every packed run in the ROM; `tools/findtiles.py` finds the ROM source of tiles in a video memory dump.
- Fonts are raw 2bpp (`text.md`). Some sprites are raw 4bpp.
- Tile order in a 16x16 BG block: t, t+1 over t+16, t+17.

## Rows: Japanese drawn as graphics

Exact ranges in `graphics.tsv`. All are packed, except the bag (`sack_*`: raw 4bpp).

| Row | Shows | Meaning | Where |
|---|---|---|---|
| logo | 負けるな！魔剣道２ | the title | title screen, behind the config and versus menus |
| card | まけるな！まけんどお２ | the title in crayon hiragana | card scenes 2, 3, 5, 6, 8 between fights |
| tenasure | 天晴 | "Splendid!" (appare) | scene 1, after the transformation, on the rising sun |
| oshimai | おしまい | "The End" | scenes C and E, last picture |
| bus | ヘロリン | made-up brand, same joke as the bus ad in game 1 | scene 4, plate on the yokai bus |
| plate_1p | じぶん | "You" | versus menu, red plate over the portrait (sprites) |
| plate_2p | てき | "Foe" | versus menu, blue plate over the portrait (sprites) |
| oyoshi | およし (neon sign, and small on the curtain below) | a bar name, "Oyoshi" | stage 2, left |
| kani, kani2 | かに天国 | "Crab Heaven" (after the Dotonbori crab restaurant) | stage 2, centre; the crab moves, so there are two tilemap frames with own upper tiles |
| kuimakuri | くいまくり | "Eat Like Mad" (after Cui-daore) | stage 2, right |
| ranger | レンジャーショウ | "Ranger Show" | stage 7, left poster |
| makeranger | マケラレンジャー (cut at the edge) | "Makeranger", hero-team pun | stage 7, right poster |
| board | brush writing, likely きけん 絶対立入禁止 (read from the enlarged tiles) | "Danger! Absolutely No Entry" | stage 4, tilted grey board |
| crate | みか (ん is cut off) | "Mandarins" | scene 1, box beside Mai in the straw mat; found in phase 8 |
| book | a few kana 5 pixels high, not readable with certainty | a title | staff roll (scene D), book in Makenpo's hand; found in phase 8 |
| notice | red scribble 5 pixels high, not readable with certainty | - | stage 2, small board under kuimakuri; found in the playtest |
| sack_up, sack_tilted, sack_down, sack_down2 | a kanji and ゴミ, by its shape | "... trash" | Maririn's trash bag in fight 5: raw 4bpp sprites, four drawings (`repack.SPRITES`, `gfx.SACKS`); found in the playtest |

Warp scenes that show each: logo `title`; card `scene2`; tenasure `tenasure`; oshimai `oshimai`; bus `scene4`; plates `vs_me`, `vs_foe`; crate `mai`; book `staff_makenpo`; notice `sign2_right`; the bag only in fight 5, when Maririn swings it; stage signs `sign2_left`, `sign2_right`, `sign4_left`, `sign7_left`, `sign7_right`.

## English pictures

All 17 signs are redrawn (21 rows: the crab sign has two, the bag four). Checked in video memory over 400 frames of each sign's scene: no other sign changes its tiles. `tools/draw_gfx.py` draws them into `gfx/<row>.txt` (committed), the build puts them in place of the old tiles (`tools/gfx.py`, called by `english.apply`). No tilemap changes: every picture uses the tiles the Japanese had, and each block still fits its old slot. `gfx/layout.json` says which tile sits where; it was read from video memory (`python tools/gfx.py layout DUMPS`, needs `ppudump.lua` dumps of the scenes in `ROWS`).

| Row | English | Note |
|---|---|---|
| logo | MAKERUNA! MAKENDO (2) | flames, curl, eyes and the 2 are the original's; the eyes sit on the E |
| card | MAKERUNA! MAKENDO (2) | a letter in each crayon colour, none orange over the orange panel; the 2 is the original's |
| tenasure | BRA / VO! | only the 32 x 32 pixels of each kanji have tiles of their own, the rest of the sun is mirrored |
| oshimai | The End | |
| bus | HERO | room for four letters; game 1's bus ad has the full HERORIN |
| plates | ME, FOE | as MY FIGHTER / MY FOE in the versus list; FOE sits a pixel to the right to pack into its slot |
| oyoshi | OYOSHI | twice, neon and curtain |
| kani | CRAB HEAVEN | |
| kuimakuri | GORGE | five cells, the first and the fourth share their tiles (く) |
| ranger, makeranger | RANGER SHOW, MAKERANGER | the 32 pixels of RANGER are the same tiles on both posters |
| board | KEEP OUT! | reads down the board; きけん is dropped (D13) |
| crate | ORA | the picture's edge cuts it off as it did みか(ん): ORA(NGES), over the drawn mandarin |
| book | two gold title lines | no room for a word |
| notice | EAT | suits the food signs around it |
| sack_* | TRASH | follows each drawing's tilt; the green name field above it stays |

## Looked at, nothing to redraw

- Illegible squiggles: the side strip, far billboard, price plates and menus of stage 2, wall plates of tileset `168000`.
- Already Latin: DATAM POLYSTAR, HUD (LV, EXP), VS, stadium boards (stage 1), staff roll, `©1995`.
- 勝負！, 一本！ and the other judge's calls are text (`text.md`), not graphics; so are the menus.

## How it was surveyed

Static: all 223 packed runs (33,845 tiles) from `packscan.py` drawn and read, plus raw 2bpp and 4bpp sweeps of all 64 banks; the only lettering outside this list is the fonts (the sweep missed the bag; the fighters' sprites were read again after the playtest, nothing else found). Screens: attract story, title, config and versus menus, all 15 scenes except 3, 5 and 6 (same card, other picture), full maps of stages 1-9, start of fights, both posters and signs traced to ROM. Not seen in motion: level-up, continue and game over screens and the "extra screen" (their text is in the tables, their tiles are in the sweep).
