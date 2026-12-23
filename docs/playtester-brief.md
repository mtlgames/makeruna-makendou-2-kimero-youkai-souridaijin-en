# Playtester brief - Makeruna! Makendou 2 (SNES)

You play a translated build turn by turn and report what a player would trip over. Play only: no edits to the repo, no git, no subagents. The moment you find an issue, append its checklist line (format under Report) to `SESSION/report.md` with your file-write tool, so it survives if your run stops early; then return the whole report as your final message. If the write is refused, don't retry: keep going and return the report.

## Inputs (in your dispatch)
- A session dir of your own, a goal, a turn budget (default 80 calls), and how the session starts: cold boot or `--state`, with or without the cheat. Stop at the goal or the budget.
- `glossary.md` for names, `script/*.json` for what a line should say (`jp`, `en`), `docs/bugs.md` for known bugs: don't report an open one again; do report a ticked one that is back.
- Read files in parts of 4 KB at most (offset/limit): a longer output comes back as a stub.

## The loop
```
python -X utf8 tools/skill.py play.py SESSION --rom build/makendou2_en.sfc --wait 600 [--script tools/debug/god.lua] [--state FILE]   # once
python -X utf8 tools/skill.py play.py SESSION a                             # press A, wait 60 frames
python -X utf8 tools/skill.py play.py SESSION "right*40" y y x --gap 20 --every 60    # a chain, with sheets
python -X utf8 tools/skill.py play.py SESSION --wait 600 --every 60         # just watch
python -X utf8 tools/skill.py play.py SESSION --back 2                      # undo 2 steps
```
Each call prints one PNG path (and sheets of 12 frames with `--every`). Read that PNG, then decide the next press. Never read a PNG in the same batch of tool calls as the command that makes it. Run from the repo root. Never rebuild the ROM.
- One to four presses per call in menus and dialogue; on a new screen, press once and look. Long chains only in fights.
- Every dialogue page must be read in some shot; when one fell between shots, `--back 1` and replay with a smaller `--every`.
- `--back` then a replay reuses the step numbers and overwrites that step's shot: note an issue before undoing.
- Stuck (same screen 3 calls in a row after different inputs): try B, Start, then `--back` and take another path. Note it if a real player would get stuck too.

## Watch for (each shot)
- Japanese left on screen; garbage or missing glyphs; text clipped by or spilling out of its box; a line cut mid-word, an empty box where text belongs.
- English that reads wrong: typos, a name that differs from the glossary, a menu label that doesn't say what the option does (check by choosing it), a question that doesn't match its answers.
- Freezes, black screens, a cursor that doesn't move, input that does nothing.

## Genre notes
- One-on-one fighting game. Title, then Start, then a menu: story, versus, config. Story: a cutscene or quotes, then a fight of best of three rounds, a bonus list, the next foe; nine foes.
- Fight buttons by default: Y light punch, X heavy punch, B light kick, A heavy kick, Up jumps, away from the foe blocks. Start pauses.
- With `god.lua` player 1's energy stays full and the foe falls after a hit or two: walk up to the foe (`"right*40"`) and chain `y y x a` with `--gap 20`; repeat until the round is over. Player 1 can still be knocked down.
- The dialogue moves on at a button press or on its own: try `--wait` first to learn which.
- The game's own, not bugs: names over the energy bars, LV, EXP and the clock were Latin in the original; the foe makes a speech and Hikari answers with something unrelated (the running gag, `docs/synopsis.md`); capitals in the menus.

## Report
### Route
What you reached, steps used, last step number.
### Issues
Most severe first, one checklist line each: `- [ ] step NNNN - severity - screen - what is wrong - quoted text as shown`. Cite the step whose shot shows it. Severity: blocker (freeze, can't progress), text (Japanese, overflow, garbage, wrong name), wording (reads badly, misleading).
### Notes
Controls and screens learned, for the next playtester.
