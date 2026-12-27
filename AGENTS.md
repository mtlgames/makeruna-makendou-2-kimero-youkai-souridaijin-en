# Makeruna! Makendou 2 - Kimero! Youkai Souridaijin (SNES) English translation

Skill: translate-retro-game (Claude Code: plugin, enabled in .claude/settings.json; other agents: `$(python tools/skill.py)/SKILL.md`, the skill folder that command prints). Read it before ROM, text or QA work.

## Commands (run from repo root)
- Fresh clone: `git config core.hooksPath tools/hooks`; fetch the tools (Paths); copy `tools/emu-config/mesen-settings.json` to `tools/mesen/settings.json`
- Build:    `python -X utf8 build.py`        -> build/makendou2_en.sfc (checks the dump against `rom.sha1` first; a line without English shows `[id]` and filler; `--markers` does that for all lines, -> build/marker.sfc)
- Boxes:    `python -X utf8 tools/widthgate.py`  (every box measured, all English fits; limits live in `tools/english.py`, shots in `docs/boxes.tsv`)
- Check:    `python -X utf8 tools/check.py`  (tests + lint; the pre-commit hook runs this)
- Smoke:    `python -X utf8 tools/skill.py emu.py build/makendou2_en.sfc --out work/qa/smoke --route tools/routes/boot.txt --smoke`
- Warp:     `python -X utf8 tools/skill.py emu.py build/makendou2_en.sfc --out work/qa/warp --script tools/debug/warp.lua --var "SCENE='<name>'" --frames 8000` (stops by itself at the scene, see `final.png`; scenes: `tools/debug/scenes.tsv`; options and string viewers: header of `warp.lua`; never ask the user to play to a scene)
- States:   `python -X utf8 tools/skill.py scene_states.py regen tools/debug/scenes.tsv --rom build/makendou2_en.sfc --warp tools/debug/warp.lua --out work/states --jobs 8` (every scene from a cold boot, proof shots in `work/states/`; run it in the background)
- Human QA: `python -X utf8 tools/skill.py humanqa.py serve --orca --rom build/makendou2_en.sfc --strings work/qa/strings.tsv --play-arg=--strings=work/qa/strings.tsv --play-arg=--hook=tools/debug/textlog.lua` (background; `humanqa.py watch` prints the reports; `strings.tsv` comes from `tools/tour.py`)
- Release:  `python -X utf8 tools/release.py --version X.Y` (patch + verify; never publish without the user)
- Clean:    `python -X utf8 "$(python tools/skill.py)/scripts/clean.py"` (published projects: lists rebuildable/downloadable files; `--yes` deletes)

## Paths
- Original ROM: `rom/Makeruna! Makendou 2 - Kimero! Youkai Souridaijin (Japan).sfc` (2 MiB LoROM/FastROM, no header, no SRAM; gitignored; SHA-1 in `rom.sha1`, checked by `tools/check_rom.py`). Emulator: this repo's own copy in `tools/mesen/` (MesenCE `qa-3`, https://github.com/mtlgames/MesenCE/releases/download/qa-3/Mesen_qa-3_Windows.zip; gitignored; settings in `tools/emu-config/`). Assembler `tools/asar/` (v1.91), patcher `tools/flips/` (v198). All three via `python -X utf8 tools/skill.py fetch_emu.py <mesen|asar|flips> --version <tag>`. Savestates: `work/states/`. Proof shots: `work/qa/shots/`; `docs/screenshots/` holds only the 4 project-page images.
- Text: `script/*.json` (format: `docs/re/text.md` §Script files). Tables: `tbl/`. Glossary: `glossary.md`. RE notes index: `docs/re/README.md`. Fonts and their licences: `docs/fonts.md`. English signs: `gfx/*.txt`, drawn by `tools/draw_gfx.py` (`docs/re/graphics.md` §English pictures). Story review: `python -X utf8 tools/story_pass.py`.
- First game in the series, same cast: sibling repo `../makeruna-makendou-en` (its `glossary.md` and `docs/re/` are the starting point for names and engine).

## Rulings
- Edit source files (.py .lua .asm .tbl .json) only with the file-edit tool; scripts here read and analyse, never `.replace()` and write back.
- Subagents: dispatch the agent types (translator, reviewer, visual-qa, playtester, graphics) shipped by the plugin as `translate-retro-game:<type>` (Claude Code), `.codex/agents/` (Codex) or `.opencode/agents/` (opencode), never general-purpose: their short tool list cuts each agent's start-up context from ~43k to ~9k tokens.
- The user's decisions, with the options and reasons: `docs/decisions.md`. Read it before asking the user anything; add each new ruling there the same session.
- Player bug reports: GitHub issues (`gh issue list --label bug`). Copy the attached save into `work/states/`, reproduce in the emulator, fix, commit with `Fixes #N`, and update `docs/status.md`.
- Gotchas: the harness runs `docs/status.json` checks in cmd.exe, which leaves `$(...)`, shell variables and single quotes as-is. Write checks as `python -X utf8 tools/skill.py <script>.py ARGS` with double quotes only.

## Status
`docs/status.md`: done, next, open bugs. `docs/status.json`: each phase's check and whether it passed (rules inside); flip `passes` only after its check exits 0. Update both at the end of every session.
