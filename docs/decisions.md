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
