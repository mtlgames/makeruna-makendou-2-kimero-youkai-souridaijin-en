# Decisions

The user's rulings on scope, style and trade-offs, newest last. Read before asking the user anything; if a later
decision replaces one, mark the old one "replaced by D<n>" instead of deleting it. Binding term spellings live in
`glossary.md`; this file holds the why.

| # | Date | Question | Options offered | Decision and reason |
|---|---|---|---|---|
| D1 | 2026-12-23 | Honorifics and name order | keep (-san), drop; JP or Western order | Keep honorifics; Western order (given name first). Owner's harness answer. |
| D2 | 2026-12-23 | Romanization source for names | official art, earlier patch, Hepburn | Official English names where they exist, else an earlier fan patch, else Hepburn without macrons. Owner's harness answer. |
| D3 | 2026-12-23 | Credits | stay Japanese, translate | English. Owner's harness answer. |
| D4 | 2026-12-23 | Abbreviations | engine work first (default), abbreviate | Engine work first (skill default; not contradicted by owner). |
| D5 | 2026-12-23 | Graphics text left in Japanese | none (default), list | Translate all (titles, menus, banners, cards); keep the Japanese logo only if no official English version exists. Owner's harness answer. |
| D6 | 2026-12-23 | Specs and plans | need approval, pre-approved | Pre-approved; keep going through checkpoints. Owner's harness answer. |
| D7 | 2026-12-23 | Existing saves / savestates | user's saves, none | None provided; build the debug tool as usual. Owner's harness answer. |
| D8 | 2026-12-23 | Review agent | this agent, other | claude:claude-opus-5-6:high (harness setting, wins over any other entry), run through `scripts/review_agent.py`. |
| D9 | 2026-12-23 | Title and foe names | *Kendo Rage 2*; Makeruna! Makendo 2; English puns for the foes; ROM spellings | Agent default, owner may overrule: "Makeruna! Makendo 2" and the Latin names the ROM itself shows in fights (MASOCCER, MAKKEY, ...), same rule as game 1's D9. The logo is redrawn in English letters. |
| D10 | 2026-12-23 | Fonts and boxes for the English text | messages: 8x16 fixed, VWF, tiles drawn at build time; menus: mixed case, the game's capitals; calls: 16x16, 8x16 | Agent default (D4, D6): messages in game 1's proportional 12 px font, drawn at build time, box unchanged; menus in the game's own capitals (its Latin menu words are capitals already) with wider windows; calls in the same capitals at twice the height. No abbreviations needed. |
| D11 | 2026-12-23 | ボタン (buttons), the row title in the config summary | keep, drop | Agent default: dropped; "LIGHT PUNCH Y" fills the row and says it. |
| D12 | 2026-12-23 | ｓｔ (stage) behind each name in the stage lists | MAKENDO STAGE, MAKENDO ST., name only | Agent default: name only. MASOCCER STAGE is one letter too long, and the row that opens the list says STAGE. |
| D13 | 2026-12-23 | Words of the redrawn signs | literal, romaji, free | Agent default (D5): 天晴 BRAVO!, くいまくり GORGE, ヘロリン HERO (four letters fit; game 1 has HERORIN), きけん 絶対立入禁止 KEEP OUT! (きけん, "Danger", is dropped: a second word would make the letters on the tilted board too small to read), みかん ORA(NGES), cut off by the picture's edge as before; the tiny book in the staff roll gets title lines, its kana can't be read with certainty; the logo keeps the original's eyes and flames. List: `docs/re/graphics.md`. |
| D14 | 2026-12-23 | オカマさん (what Hikari calls Macho) | drag queen, okama | Agent default: "drag queen", the mildest word that keeps the joke. |
| D15 | 2026-12-23 | Rows of the title menu: 12 and 13 letters on a grid of 8 pixels | centre each as near as the grid allows, one left edge for all | Agent default: centre each. <STORY MODE> is exact, the other two stand 4 pixels left. |
| D16 | 2026-12-24 | Publish v1.0? The agent defaults an owner might overrule were listed (title, "drag queen", OUCH MODE, Mairiyagaran, Makka Dash, EAT, TRASH, quote speed) | publish, change first | Owner, after a human QA session: "all good", publish. The defaults stand. |
