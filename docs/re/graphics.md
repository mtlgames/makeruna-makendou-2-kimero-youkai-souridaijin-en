# Graphics text

## Formats - verified

- **Packed 4bpp tiles** (unpacker `$00:8788`, called as `JSL $00:8033` with `$0E00` = tile count, `$0E02` = source, `$0E05` = WRAM target). Per tile: 4 bytes = the 8 pixels of row 0, low nibble first; then for rows 1-7 a mask byte and one nibble per set bit (padded to a byte), a clear bit repeats row 0. `tools/packtiles.py` packs and unpacks, byte-exact on every block of all 15 scenes.
- **Block pointers**: `$05:923A`, 5 bytes each `[count][24-bit address]`: 0-9 fight stages, A title logo, B-C others. Scenes: `$03:8000` (`tools/scenescript.py` lists them). Both hold full 24-bit addresses, so a block that grows can move to free space.
- `tools/packscan.py OUTDIR` finds and unpacks every packed run in the ROM; `tools/findtiles.py` finds the ROM source of tiles in a video memory dump.
- Fonts are raw 2bpp (`text.md`). Some sprites are raw 4bpp.
- Tile order in a 16x16 BG block: t, t+1 over t+16, t+17.

## Rows: Japanese drawn as graphics

Exact ranges in `graphics.tsv`. All are packed.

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
| kani | かに天国 | "Crab Heaven" (after the Dotonbori crab restaurant) | stage 2, centre |
| kuimakuri | くいまくり | "Eat Like Mad" (after Cui-daore) | stage 2, right |
| ranger | レンジャーショウ | "Ranger Show" | stage 7, left poster |
| makeranger | マケラレンジャー (cut at the edge) | "Makeranger", hero-team pun | stage 7, right poster |
| board | brush writing, likely 絶対立入禁止 under one or two unread characters (guess, from a zoomed shot of warp scene `sign4_left`) | "Absolutely No Entry" | stage 4, tilted grey board |

Warp scenes that show each: logo `title`; card `scene2`; tenasure `tenasure`; oshimai `oshimai`; bus `scene4`; plates `vs_me`, `vs_foe`; stage signs `sign2_left`, `sign2_right`, `sign4_left`, `sign7_left`, `sign7_right`.

## Looked at, nothing to redraw

- Illegible squiggles: the side strip, far billboard, price plates and menus of stage 2, wall plates of tileset `168000`.
- Already Latin: DATAM POLYSTAR, HUD (LV, EXP), VS, stadium boards (stage 1), staff roll, `©1995`.
- 勝負！, 一本！ and the other judge's calls are text (`text.md`), not graphics; so are the menus.

## How it was surveyed

Static: all 223 packed runs (33,845 tiles) from `packscan.py` drawn and read, plus raw 2bpp and 4bpp sweeps of all 64 banks; the only lettering outside this list is the fonts. Screens: attract story, title, config and versus menus, all 15 scenes except 3, 5 and 6 (same card, other picture), full maps of stages 1-9, start of fights, both posters and signs traced to ROM. Not seen in motion: level-up, continue and game over screens and the "extra screen" (their text is in the tables, their tiles are in the sweep).
