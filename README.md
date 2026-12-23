# Makeruna! Makendo 2 English translation

Unofficial English fan translation of **Makeruna! Makendou 2: Kimero! Youkai Souridaijin** (負けるな！魔剣道２ 決めろ！妖怪総理大臣, Super Famicom, Datam Polystar, 1995): the source text and tools that build the patch.

**Just want to play?** Download the patch from [Releases](../../releases) and follow its README. This repository holds no game data you can play; you need your own dump of the Japanese game.

**Found a bug?** [Report it](../../issues/new/choose): untranslated text, typos, overflow, crashes. Attaching a savestate helps most.

The first game: [Makeruna! Makendo](https://github.com/mtlgames/makeruna-makendou-en).

## Translation status

| Part | Status |
|---|---|
| Story, fight quotes, opening text, ending | Translated |
| Menus, settings, versus lists, judge's calls | Translated |
| Hidden extra mode | Translated |
| Title logo, signs in the stages, pictures with writing | Redrawn in English |
| Fighter names in fights, energy bars | Already in Latin letters in the original, unchanged |
| Staff roll | Already in Latin letters, unchanged; its picture of a book redrawn |
| Music, sound, shouts in fights | Unchanged |

Tested in MesenCE (Mesen, build qa-3), not on real hardware.

Known issues: see [Issues](../../issues).

## What's here

| Path | What it is |
|---|---|
| `script/` | Every text block: original Japanese and English. Translation fixes go here. |
| `gfx/` | The redrawn signs, as text files. |
| `asm/text.asm` | The English text engine. |
| `glossary.md` | Binding names, terms and style rules. |
| `build.py`, `tools/` | Python build chain: extract, insert, lint, release. |
| `tests/` | pytest suite; needs the ROM. |
| `docs/re/` | Reverse-engineering notes. |
| `docs/decisions.md`, `docs/status.md`, `docs/status.json` | Rulings with their reasons; current progress and open bugs; each phase's check and whether it passed. |
| `docs/fonts.md` | Fonts used and their licences. |
| `AGENTS.md` | Instructions for coding agents (`CLAUDE.md` points to it). |
| `.codex/agents/`, `.opencode/agents/` | Subagent types (translator, reviewer, visual QA, playtester, graphics) for Codex and opencode; Claude Code gets them from the plugin. |

## Build your own patched ROM

Needs Windows, Python 3.12+ with pytest, and your own dump of the Japanese game.

```sh
git clone https://github.com/mtlgames/makeruna-makendou-2-kimero-youkai-souridaijin-en
cd makeruna-makendou-2-kimero-youkai-souridaijin-en
# copy your dump to: rom/Makeruna! Makendou 2 - Kimero! Youkai Souridaijin (Japan).sfc
#   (2097152 bytes, no copier header, CRC32 A20FBB88, MD5 ec5ab7a3224ac61106d1fe5b27c745e7,
#   SHA-1 f42ef34806a6cef98400d95f923d827380a65430; the build refuses any other dump, see rom.sha1)
# put the asar assembler v1.91 (https://github.com/RPGHacker/asar/releases) in: tools/asar/asar.exe
python -X utf8 build.py                                # -> build/makendou2_en.sfc
python -X utf8 tools/check.py                          # tests + text lint
```

## Support

If you enjoy this translation, you can support my work on Ko-fi:

[![Support me on Ko-fi](https://ko-fi.com/img/githubbutton_sm.svg)](https://ko-fi.com/minhnhattonthat)

## Licence

Tools and English translation: MIT. The original Japanese text in `script/` is Datam Polystar's and is included only so the translation can be checked against it. Makeruna! Makendou 2 is (c) Datam Polystar; this project is not affiliated with them. Do not share patched ROMs.

The translation was made with extensive AI assistance (Claude by Anthropic). Corrections are very welcome.
