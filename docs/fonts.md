# Fonts

Every font or glyph sheet the build reads ends up inside the released patch, so its licence must allow that. One row
per file; a font with no known licence doesn't go into a release.

| File | Source (URL, version) | Licence | Redistributable in a patch | Used for | Changes made |
|---|---|---|---|---|---|
| `fonts/dialogue.bdf` | Ark Pixel Font 12px proportional latin, https://github.com/TakWolf/ark-pixel-font/releases/tag/2026.11.10 (copied from `../makeruna-makendou-en`) | OFL 1.1 (`fonts/OFL.txt`) | yes | message boxes, intro, ending | ASCII only; W redrawn 7 px wide |

Menus and fight calls use the game's own capitals, taken from the player's dump at build time; `tools/english.py` adds the punctuation (`MARKS`) and doubles the height for the calls.
