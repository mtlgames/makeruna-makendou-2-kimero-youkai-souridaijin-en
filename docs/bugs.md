# Bugs and playtest reports

## Playtest of the release candidate, 2026-12-23

Six agent players: opening and fights 1-3, fights 4-6, fights 7-8, fight 9 and the ending, versus and the hidden modes, losing. The whole story was played twice from the title, on the default and on the hardest level. No blocker, no freeze.

- [x] W16.00 - one setting was called DIFFICULTY in the list and LEVEL in the summary - fixed: COM LEVEL and LEVEL (DIFFICULTY and the longest setting don't fit one summary row)
- [x] W17.03 V8006.3 - もうしない, "I QUIT" read like a way out of the menu - fixed: OUCH MODE, OUCH
- [x] M15 - "teach ya good just how" was clumsy - fixed: "teach ya plenty about how"
- [x] M2A - broken after two words though it fits one row - fixed: one row
- [x] M7D - "must not have forgiven" read like a ban - fixed: "I suppose he couldn't forgive Mai-san"
- [x] M96 - the colon announced text that never comes - fixed: "Sorry about this bonus!" (without the colon the old line looked cut off)
- [x] Fight quotes left the screen before five English rows could be read - fixed: `QuoteWait`, time by word count
- [x] Trash bag in fight 5 and the small board in stage 2 were still Japanese - fixed: rows `sack_*` and `notice` (`docs/re/graphics.md`)
- [x] Window 14 - SOUND MODE's box ended on its parent's border - fixed: narrower
- [x] Title menu - left edges are ragged - ruled: the entries are centred one by one on purpose (D15)
