# Engine

A fighting game, engine unrelated to game 1 (`../makeruna-makendou-en`): no code or table address carries over. LoROM + FastROM (`$FFD5` = 30), 2 MiB, no SRAM: nothing is ever saved. Everything here is verified in the emulator unless marked guess.

## Flow

- Cold boot: DATAM logo, attract story (scene 0), title at about frame 1200. PUSH START, then the menu (story / versus / config); it ignores input for about 200 frames after it appears.
- Main loop entry `$00:A05C`. `$7F:0021` != 0 skips the title and starts story mode at stage `$078C` (1-9, 10 = after the last), `$7F:0020` != 0 skips the scene before it, `$0789` = 0 one player.
- Story: scene 1, then fights 1-9 (Masoccer, Makkey, Madonna, Garekky, Maririn, Macho, Makenka, Makenro, Makenpo) with quote boxes before and after, scenes 4 / 7 / 9 / A on the way, card scenes 2, 3, 5, 6, 8 in between, then C or E and the staff roll D.
- From a story start with `STAGE`, the fight itself begins at about frame 1650.

## Cutscenes

- `$01:9800` runs scene `$0EAB` (0-E). Scripts: `$01:81DA` (15 pointers, bank `$03`), byte opcodes, jump table `$01:9C9C`; operand sizes in `tools/scenescript.py`. Opcodes 20 and 24 show message `[id]`.
- Scene tables indexed by `$0EAB`: font set `$01:A75D`, message window `$01:A7C6`, pictures `$03:8000`.
- `python -X utf8 tools/scenescript.py` prints each scene's messages and picture blocks.

## Who says what

Fight quotes: tables at `$02:9170` (before a story fight: foe, player, foe), `$02:918B` (versus), `$02:919F` (player won), `$02:91A8` (player lost), `$02:91B1` (versus win); 0D-0F are the continue screen. `strings.tsv` column `where` has it per message (f0 = Hikari/Makendo, f1-f9 = the foes in story order).

## Video

| Screen | BG1 map | BG2 map | BG3 map / tiles | Tiles |
|---|---|---|---|---|
| Fight | word `7800` | word `3C00` | `7C00` / `6000`, 8x8 | BG1/2 at word 0, 16x16 |
| Cutscene | word `5800` | word `7400` | `7C00` / `6000`, 16x16 | same |

Sprites: 16x16 small size, tiles at word `4000`.

## Debug hooks for later phases

`tools/debug/survey.lua` (used for all recon shots): `SCENE=n` plays a cutscene first, `STAGE=n` starts a fight. It is the base for `warp.lua` in phase 2. Player and foe energy addresses are not found yet: a fight has to be won or lost by play until then.
