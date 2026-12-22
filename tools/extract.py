"""The game's text as JSON in script/ (format: docs/re/text.md, "Script files").

    python -X utf8 tools/extract.py     write the script files that are missing; never touches one that exists

build.py calls apply() to put the script's English, or its Japanese while a line has none, into repack.py's parts."""
import json

import battletext
import repack
import scenescript
import windows
from msgtext import ROOT, rom

SCRIPT = ROOT / "script"
SPEAKERS = "Hikari Masoccer Makkey Madonna Garekky Maririn Macho Makenka Makenro Makenpo".split()
VALUE_SCENES = {0x8006: "difficulty now set", 0x8007: "time now set", 0x8008: "sound now set"}
NOTES = {"W20.02": "reads コンフィグモード", "C0F": "元気, spread over 3 cells", "C0E": "時間, spread over 3 cells",
         "C0C": "完勝, spread over 4 cells", "C11": "合計, spread over 3 cells", "C19": "the blank holds the new level"}


def window_lists(parts):
    """{text key: [window ids]} of the menu lists; message windows have no text of their own."""
    out = {}
    for i, win in enumerate(parts["windows"]):
        if parts["window_texts"][win[4]][1] is not None:
            out.setdefault(win[4], []).append(i)
    return out


def dump(data, parts):
    """{file name: [entries]} with empty English."""
    files, use, scenes = {}, scenescript.usage(data), scenescript.scenes(data)
    texts = [text for text, _ in parts["messages"]]
    for i, text in enumerate(texts):
        where = use[i][0]
        kind, _, rest = where[0].partition(" ")
        name = f"scene{rest}" if kind == "scene" else "extra" if kind == "extra" else "quotes"
        entry = {"id": f"M{i:02X}", "scene": "; ".join(where)}
        if name == "quotes" and i:
            entry["speaker"] = SPEAKERS[int(where[0][-1])]
        entry["box"] = f"win{scenes[int(rest, 16)][1]:02X}" if kind == "scene" else "win2C" if kind == "extra" else "quote"
        # one box that fills up is several messages, each with more of the same text: `dup` keeps them in one batch
        whole = max((j for j, t in enumerate(texts) if text.strip("■　") and t.startswith(text) and use[j][0] == where),
                    key=lambda j: len(texts[j]), default=i)
        if whole != i or any(j != i and t.strip("■　") and text.startswith(t) and use[j][0] == where for j, t in enumerate(texts)):
            entry["dup"] = f"M{whole:02X}"
        files.setdefault(name, []).append(entry | {"jp": text, "en": ""})

    menu = files["menus"] = []
    for key, ids in window_lists(parts).items():
        items = parts["window_texts"][key][1]
        for n, item in enumerate(items):
            menu.append({"id": f"W{ids[0]:02X}.{n:02d}", "scene": "window " + ", ".join(f"{i:02X}" for i in ids),
                         "box": f"win{ids[0]:02X}", "jp": windows.item_text(item, windows.menu_font(items)), "en": ""})
    for code, values in parts["values"].items():
        for n, value in enumerate(values):
            menu.append({"id": f"V{code:04X}.{n}", "scene": f"window 1C, {VALUE_SCENES[code]}", "box": f"value{code:04X}",
                         "jp": windows.item_text(value, windows.menu_font(None)).rstrip("　"), "en": ""})
    files["calls"] = [{"id": f"C{i:02X}", "scene": "fight, 16x16 letters" if parts["calls"][i][0] else "fight, 8x8 name",
                       "box": "call" if parts["calls"][i][0] else "name", "jp": text, "en": ""}
                      for i, _, _, text in battletext.entries(data)]
    for entry in (e for entries in files.values() for e in entries):
        if entry["id"] in NOTES:
            entry["notes"] = NOTES[entry["id"]]
    return files


def load():
    """{id: entry} of every script file."""
    out = {}
    for path in sorted(SCRIPT.glob("*.json")):
        for entry in json.loads(path.read_text(encoding="utf-8")):
            assert entry["id"] not in out, f"{path.name}: {entry['id']} twice"
            out[entry["id"]] = entry
    return out


def apply(parts, script):
    """repack.py's parts with the text of `script` ({id: entry}) in place of the dump's own."""
    text = {i: e["en"] or e["jp"] for i, e in script.items()}
    new = dict(parts)
    new["messages"] = [(text[f"M{i:02X}"], codes) for i, (_, codes) in enumerate(parts["messages"])]
    new["window_texts"] = dict(parts["window_texts"])
    for key, ids in window_lists(parts).items():
        header, items = parts["window_texts"][key]
        font = windows.menu_font(items)
        new["window_texts"][key] = (header, [windows.item_words(text[f"W{ids[0]:02X}.{n:02d}"], font)
                                             for n in range(len(items))])
    new["values"] = {code: [windows.item_words(text[f"V{code:04X}.{n}"], windows.menu_font(None)) for n in range(len(values))]
                     for code, values in parts["values"].items()}
    new["calls"] = [(big, battletext.encode(text[f"C{i:02X}"], big)) for i, (big, _) in enumerate(parts["calls"])]
    return new


if __name__ == "__main__":
    R = rom()
    SCRIPT.mkdir(exist_ok=True)
    for name, entries in dump(R, repack.unpack(R)).items():
        path = SCRIPT / f"{name}.json"
        if path.exists():
            print(f"{path.name}: exists, kept")
            continue
        path.write_text(json.dumps(entries, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
        print(f"{path.name}: {len(entries)} entries")
