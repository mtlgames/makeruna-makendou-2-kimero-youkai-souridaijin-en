"""Graphics text: which packed tiles make up each sign of docs/re/graphics.tsv, and the English art of gfx/*.txt.

    python -X utf8 tools/gfx.py layout DUMPS         write gfx/layout.json from video memory dumps (DUMPS/d_<scene>/)
    python -X utf8 tools/gfx.py show ROW OUT.png [en] [ZOOM]   a row's picture, Japanese or English, in its own colours

gfx/<row>.txt: one character a pixel, a hex digit = colour index, "." = as the game has it. tools/draw_gfx.py writes them.
redraw() puts them into the pictures of repack.unpack(); build.py calls it through english.apply()."""
import json
import re
import sys
from pathlib import Path

import packtiles

ROOT = Path(__file__).resolve().parents[1]
ART = ROOT / "gfx"
# row: (scene of tools/debug/scenes.tsv, background, picture block, tile number of its first tile in video memory,
#       x, y, width, height in the background's 512x512 map)
ROWS = {
    "logo": ("title", 1, 0x0DC800, 0, 48, 24, 160, 128),
    "card": ("scene2", 1, 0x193DC8, 0, 32, 16, 192, 48),
    "tenasure": ("tenasure", 2, 0x191D8A, 0x200, 48, 16, 160, 96),
    "oshimai": ("oshimai", 1, 0x1C8000, 0, 16, 16, 112, 80),
    "bus": ("scene4", 1, 0x1A8000, 0, 80, 40, 48, 40),
    "oyoshi": ("sign2_left", 2, 0x150000, 0, 64, 336, 64, 48),
    "kani": ("sign2_left", 2, 0x150000, 0, 128, 336, 128, 32),
    "kani2": ("fight2", 2, 0x150000, 0, 128, 336, 128, 32),  # the crab moves: its other tilemap frame, with own upper tiles
    "kuimakuri": ("sign2_left", 2, 0x150000, 0, 336, 328, 112, 32),
    "ranger": ("sign7_right", 2, 0x178000, 0, 64, 384, 64, 40),
    "makeranger": ("sign7_right", 2, 0x178000, 0, 384, 384, 64, 40),
    "board": ("sign4_left", 2, 0x160000, 0, 152, 336, 64, 96),
    "crate": ("mai", 2, 0x19CBB4, 0, 184, 56, 24, 24),
    "book": ("staff_makenpo", 1, 0x1E0000, 0x200, 128, 120, 24, 16),
    "notice": ("sign2_right", 2, 0x150000, 0, 400, 384, 24, 8),
}
# Maririn's trash bag, four drawings of 16x16 sprites: (block of repack.SPRITES, the first tile of each sprite). A sprite's
# lower half lies one row of its strip behind: 16 tiles, but 10 from tile 64, 12 from tile 84 and 8 from tile 140.
# Dump "sack" = any moment of fight 5 with the sack in sight.
SACKS = {
    "sack_up": (0x166800, [[108, 110, 112, 114], [116, 118, 120, 122], [140, 142, 144, 146]]),
    "sack_tilted": (0x12D800, [[0, 2, 4], [6, 8, 10], [12, 14, -99]]),  # -99 = no sprite there
    "sack_down": (0x166800, [[0, 2, 4, 6], [8, 10, 12, 14], [64, 66, 68, 70]]),
    "sack_down2": (0x166800, [[36, 38, 40, 42], [44, 46, 84, 86], [88, 90, 92, 94]]),
}
# the versus menu's plates are three 16x16 sprites; their upper and lower tiles are two pictures: (scene, first tile in both)
PLATES = {"plate_1p": ("vs_me", 2), "plate_2p": ("vs_foe", 8)}
PLATE_BLOCKS = [0x0D8000, 0x0D819B]
PLATE_PALETTE = 2


def make_layout(dumps):
    """{row: {block, colours, cells}}; cells = rows of [tile of the block, palette, flips] (bit 0 left-right, bit 1 upside down);
    block = a list when every row of cells has its own."""
    out = {}
    for row, (scene, bg, block, base, x0, y0, width, height) in ROWS.items():
        folder = Path(dumps) / f"d_{scene}"
        vram, regs = next(folder.glob("*.vram.bin")).read_bytes(), next(folder.glob("*.ppu.txt")).read_text()
        at = 2 * int(re.search(rf"layers\[{bg - 1}\]\.tilemapAddress=(\d+)", regs)[1])
        cells = []
        for y in range(y0 // 8, (y0 + height) // 8):
            cells.append([])
            for x in range(x0 // 8, (x0 + width) // 8):  # 16x16 cells: tiles t, t+1 over t+16, t+17
                pos = at + 2 * (y // 2 % 32 * 32 + x // 2 % 32)
                word = vram[pos] | vram[pos + 1] << 8
                flips = word >> 14
                tile = (word & 0x3FF) + (x % 2 ^ flips & 1) + 16 * (y % 2 ^ flips >> 1)
                cells[-1].append([tile - base, word >> 10 & 7, flips])
        out[row] = {"block": block, "colours": colours(folder), "cells": cells}
    for row, (scene, first) in PLATES.items():
        out[row] = {"block": PLATE_BLOCKS, "colours": colours(Path(dumps) / f"d_{scene}", 128),  # sprites use the upper half
                    "cells": [[[first + x, PLATE_PALETTE, 0] for x in range(6)] for _ in PLATE_BLOCKS]}
    for row, (block, sprites) in SACKS.items():
        out[row] = {"block": block, "colours": colours(Path(dumps) / "d_sack", 128),
                    "cells": [[[t + x + half * (10 if 64 <= t < 84 else 12 if 84 <= t < 108 else 8 if t >= 140 else 16), 0, 0]
                               for t in tiles for x in (0, 1)] for tiles in sprites for half in (0, 1)]}
    return out


def blocks(row):
    """The picture block of each row of cells."""
    return row["block"] if isinstance(row["block"], list) else [row["block"]] * len(row["cells"])


def colours(folder, first=0):
    """128 colours of the dump's palette memory as rrggbb."""
    raw = next(folder.glob("*.pal.bin")).read_bytes()[2 * first:2 * first + 256]
    words = [raw[i] | raw[i + 1] << 8 for i in range(0, len(raw), 2)]
    return ["".join(f"{(w >> s & 31) * 255 // 31:02x}" for s in (0, 5, 10)) for w in words]


def layout():
    return json.loads((ART / "layout.json").read_text(encoding="utf-8"))


def picture(pictures, row):
    """Rows of colour indices as the screen shows them; a tile outside the block is 0."""
    out = [[0] * (8 * len(row["cells"][0])) for _ in range(8 * len(row["cells"]))]
    for cy, (line, block) in enumerate(zip(row["cells"], blocks(row))):
        tiles = pictures[block]
        for cx, (tile, _, flips) in enumerate(line):
            if 0 <= tile < len(tiles) // 32:
                for y, pixels in enumerate(packtiles.pixels(tiles[32 * tile:32 * tile + 32])):
                    y = 7 - y if flips & 2 else y
                    out[8 * cy + y][8 * cx:8 * cx + 8] = pixels[::-1] if flips & 1 else pixels
    return out


def art(name):
    path = ART / f"{name}.txt"
    return path.read_text(encoding="ascii").split() if path.exists() else []


def redraw(pictures):
    """The pictures with the English art in. ValueError when a tile would need different pixels in two places."""
    out = {at: bytearray(tiles) for at, tiles in pictures.items()}
    done = {}  # (block, tile): (its new pixels, the first row that drew them)
    for name, row in layout().items():
        lines, old = art(name), picture(pictures, row)
        for cy, (line, block) in enumerate(zip(row["cells"], blocks(row)) if lines else []):
            for cx, (tile, _, flips) in enumerate(line):
                new = [lines[8 * cy + y][8 * cx:8 * cx + 8] for y in range(8)]
                if new == ["." * 8] * 8:
                    continue
                if not 0 <= tile < len(out[block]) // 32:
                    raise ValueError(f"gfx/{name}.txt: the tile at {cx},{cy} is not in the block")
                new = [[c if ch == "." else int(ch, 16) for ch, c in zip(text, old[8 * cy + y][8 * cx:8 * cx + 8])]
                       for y, text in enumerate(new)]
                new = [r[::-1] if flips & 1 else r for r in (new[::-1] if flips & 2 else new)]
                if done.setdefault((block, tile), (new, name))[0] != new:
                    raise ValueError(f"gfx/{name}.txt: tile {tile:X} at {cx},{cy} is drawn twice with different pixels "
                                     f"(first in {done[block, tile][1]})")
                out[block][32 * tile:32 * tile + 32] = packtiles.planar(new)
    return {at: bytes(tiles) for at, tiles in out.items()}


def shared():
    """{row: [(x, y, tile, how often the row shows it)]} of the tiles a row shows more than once."""
    out = {}
    for name, row in layout().items():
        flat = [(x, y, (block, c[0])) for y, (line, block) in enumerate(zip(row["cells"], blocks(row))) for x, c in enumerate(line)]
        numbers = [t for *_, t in flat]
        out[name] = [(x, y, t[1], numbers.count(t)) for x, y, t in flat if numbers.count(t) > 1]
    return out


def show(name, path, english=False, zoom=4):
    from PIL import Image

    import repack
    from msgtext import rom
    pictures, row = repack.unpack(rom())["pictures"], layout()[name]
    pic = picture(redraw(pictures) if english else pictures, row)
    image = Image.new("RGB", (len(pic[0]), len(pic)))
    for y, line in enumerate(pic):
        for x, c in enumerate(line):
            palette = row["cells"][y // 8][x // 8][1]
            image.putpixel((x, y), tuple(bytes.fromhex(row["colours"][16 * palette + c])) if c else (255, 0, 255))
    image.resize((image.width * zoom, image.height * zoom), 0).save(path)


if __name__ == "__main__":
    if sys.argv[1] == "layout":
        rows = ",\n".join(f'"{k}": {json.dumps(v, separators=(",", ":"))}' for k, v in make_layout(sys.argv[2]).items())
        ART.mkdir(exist_ok=True)
        (ART / "layout.json").write_text(f"{{\n{rows}\n}}\n", encoding="utf-8", newline="\n")
        print({k: len({t for *_, t, _ in v}) for k, v in shared().items()})
    else:
        zooms = [int(a) for a in sys.argv[4:] if a.isdigit()]
        show(sys.argv[2], sys.argv[3], "en" in sys.argv, *zooms)
