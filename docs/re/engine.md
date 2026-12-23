# Engine

A fighting game, engine unrelated to game 1 (`../makeruna-makendou-en`): no code or table address carries over. LoROM + FastROM (`$FFD5` = 30), 2 MiB, no SRAM: nothing is ever saved. Everything here is verified in the emulator unless marked guess.

## Flow

- Cold boot: DATAM logo, attract story (scene 0), title at about frame 1200. PUSH START, then the menu (story / versus / config); it ignores input for about 200 frames after it appears.
- Main loop entry `$00:A05C`. `$7F:0021` != 0 skips the title and starts story mode at stage `$078C` (1-9, 10 = after the last), `$7F:0020` != 0 skips the scene before it, `$0789` = 0 one player.
- Story: scene 1, then fights 1-9 (Masoccer, Makkey, Madonna, Garekky, Maririn, Macho, Makenka, Makenro, Makenpo) with quote boxes before and after, scenes 4 / 7 / 9 / A on the way, card scenes 2, 3, 5, 6, 8 in between, then the staff roll D and, by difficulty, E or C (§ below).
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

## Fight state - verified (poked by `tools/debug/warp.lua`)

- Direct page `$0800`; side 1 at `$0800`, side 2 at `$0860` (add `$60` to each address below).
- `$0800` character (0-9), `$0804` energy (word; 0 ends the round, tested at `$00:ADE2`), `$0812` magic (word), `$0815` level, `$0816` experience (word), `$0D17` 1 = played by the computer, `$0D18` rounds won (bit 1 = match won).
- `$0788` clock (bit 7 set = no limit), `$078A` difficulty 0-3 (kept in `$7F:0009`), `$078B` round, `$0789` mode: bit 0 versus, bits 1-2 the computer plays side 1 / 2 (kept in `$7F:000A`, which the lists reload).
- `$07B5` match result: bit 7 = left the fight loop / quit, 0 = next stage, positive = stage again (continue).
- After the match: `$01:C003` win or lose quote, then the continue countdown (`$0A81` seconds; Start = yes).

## Menus - verified

- `$01:C00C` title, `$01:C006` main menu (cursor `$0A8A`), `$01:D3D4` settings (cursor `$0A8C`, opened window `$0A92` = 17 + row), `$01:C009` versus lists (`$0A8C` / `$0A8D` rows, `$0A8E` / `$0A8F` bit 7 = ready).
- New button presses: pad 1 `$A4`/`$A5`, pad 2 `$A6`/`$A7` (Start = `$A5` bit 4, A = `$A4` bit 7).

## Hidden modes - verified by poking the flag, the button codes only read from the code

| Flag | Code read on the title screen | What it opens |
|---|---|---|
| `$0EAE` | `$01:CB9B`: Select 8 times | the extra mode: `$01:C018` one list, message 95 + stage before each fight (`$01:C01B`), 9E after a loss (`$01:C01E`) |
| `$0EAD` | `$01:CB4A`: Up Down Left Right L R Up Down | "DISP DEBUG MODE": plays any cutscene (`$01:C015`) |
| `$7F:0022` | `$01:CB01`: X Y A B X Y A B | versus lists show a ninth fighter and stage, Makenpo (windows 21-24 instead of 08, 09, 0E, 0F) |

## Debug tool

`tools/debug/warp.lua` lands on any scene of `tools/debug/scenes.tsv` from a cold boot and shows every string: scenes `messages`, `intro`, `ending_text`, `staff` (messages), `windows` (menus), `calls` (fight names and calls). Usage in its header. States and proof shots: `work/states/`.

`tools/tour.py` runs them all, and plays whole modes without input: `story` (fight 1 to THE END, about 43,000 frames), `extra_run` (26,000), a lost fight, four drawn rounds, a versus match, the attract loop. THE END stays up until Start. The difficulty (`$078A`) picks what follows scene A, the last talk (`$00:A5BA`): 0 nothing, 1 scene D (staff roll), 2 scene D and then E, 3 scene D and then C ("By the way..."). The tour plays the story at difficulty 1 and shows C and E by warp; `SCENE='ending'` with `LEVEL=2` or `3` plays up to them (both seen: messages 85-87 after the staff roll).
