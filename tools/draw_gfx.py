"""Draw the English pictures of the graphics rows into gfx/*.txt (form: tools/gfx.py). Needs Pillow and the original ROM;
the build only reads the results, so run it after a change here:  python -X utf8 tools/draw_gfx.py [ROW ..]

Pictures are lists of rows of colour indices, as gfx.picture() gives them. Fonts and licences: docs/fonts.md."""
import math
import sys
from collections import Counter

from PIL import Image, ImageDraw, ImageFont

import repack
from gfx import ART, ROOT, layout, picture
from msgtext import rom

LAYOUT, PICTURES = layout(), repack.unpack(rom())["pictures"]
THIN = {  # 3 or 4 pixels wide, 5 rows; `tall` repeats rows for the higher sizes
    "A": ".##. #..# #### #..# #..#", "E": "### #.. ##. #.. ###", "G": ".### #... #.## #..# .###", "H": "#..# #..# #### #..# #..#",
    "I": "# # # # #", "K": "#..# #.#. ##.. #.#. #..#", "M": "#...# ##.## #.#.# #...# #...#", "N": "#..# ##.# #.## #..# #..#",
    "O": ".##. #..# #..# #..# .##.", "R": "###. #..# ###. #.#. #..#", "S": ".### #... .##. ...# ###.", "T": "### .#. .#. .#. .#.",
    "W": "#...# #...# #.#.# ##.## #...#", "Y": "#.# #.# .#. .#. .#.",
}
BOLD = {  # 5 wide, 7 rows, strokes 2 wide
    "A": ".###. ##.## ##.## ##### ##.## ##.## ##.##", "B": "####. ##.## ##.## ####. ##.## ##.## ####.",
    "C": ".#### ##... ##... ##... ##... ##... .####", "E": "##### ##... ##... ####. ##... ##... #####",
    "H": "##.## ##.## ##.## ##### ##.## ##.## ##.##", "N": "##..# ###.# ##### ##.## ##..# ##..# ##..#",
    "R": "####. ##.## ##.## ####. ##.## ##.## ##.##", "V": "##.## ##.## ##.## ##.## ##.## .###. ..#..", " ": ".. .. .. .. .. .. ..",
    "D": "####. ##.## ##.## ##.## ##.## ##.## ####.", "F": "##### ##... ##... ####. ##... ##... ##...",
    "L": "##... ##... ##... ##... ##... ##... #####", "M": "##...## ###.### ####### ##.#.## ##...## ##...## ##...##",
    "O": ".###. ##.## ##.## ##.## ##.## ##.## .###.", "W": "##...## ##...## ##...## ##.#.## ####### ###.### ##...##",
    "!": "## ## ## ## .. .. ##",
}
TALL = {5: [0, 1, 2, 3, 4], 7: [0, 1, 1, 2, 3, 3, 4], 9: [0, 1, 1, 1, 2, 3, 3, 3, 4], 11: [0, 1, 1, 1, 1, 2, 3, 3, 3, 3, 4]}


# ---- masks: rows of booleans
def pixel_text(text, font=THIN, height=None, gap=1):
    glyphs = [font[c].split() for c in text]
    return [[c == "#" for c in ("." * gap).join(g[r] for g in glyphs)] for r in (TALL[height] if height else range(7))]


def lettering(font, text, w, h, stroke=0, angle=0):
    """Text in a display font, stretched to exactly w x h, then turned by `angle` degrees (counter-clockwise)."""
    big = ImageFont.truetype(ROOT / "fonts" / f"{font}.ttf", 200)
    x0, y0, x1, y1 = map(int, big.getbbox(text, stroke_width=stroke))
    im = Image.new("L", (x1 - x0, y1 - y0))
    ImageDraw.Draw(im).text((-x0, -y0), text, 255, font=big, stroke_width=stroke)
    if angle:  # turn while it is still large: the edges stay clean
        im = im.resize((w * 8, h * 8), Image.Resampling.BOX).rotate(angle, Image.Resampling.BICUBIC, expand=True)
        w, h = im.width // 8, im.height // 8
    im = im.resize((w, h), Image.Resampling.BOX)
    return [[im.getpixel((x, y)) > 120 for x in range(w)] for y in range(h)]


def stretched(mask, across, rows):
    """Every pixel `across` wide; `rows` = which row of the mask each line shows."""
    return [[on for on in mask[r] for _ in range(across)] for r in rows]


def points(mask, x=0, y=0):
    return {(x + i, y + j) for j, row in enumerate(mask) for i, on in enumerate(row) if on}


def grown(pixels):
    """The pixels and everything that touches them, corners too."""
    return {(x + i, y + j) for x, y in pixels for i in (-1, 0, 1) for j in (-1, 0, 1)}


def shifted(pixels, dx, dy):
    return {(x + dx, y + dy) for x, y in pixels}


def centre(mask, x0, x1):
    return x0 + (x1 - x0 - len(mask[0])) // 2


# ---- pictures
def original(row):
    return picture(PICTURES, LAYOUT[row])


def put(pic, pixels, ink):
    for x, y in pixels:
        if 0 <= y < len(pic) and 0 <= x < len(pic[0]):
            pic[y][x] = ink


def box(x0, y0, x1, y1):
    return {(x, y) for y in range(y0, y1) for x in range(x0, x1)}


def rgb(row, x, y, c):
    entry = LAYOUT[row]
    return tuple(bytes.fromhex(entry["colours"][16 * entry["cells"][y // 8][x // 8][1] + c]))


def index(row, x, y, colour):
    """The opaque colour of this cell's palette closest to `colour`."""
    return min(range(1, 16), key=lambda c: sum((a - b) ** 2 for a, b in zip(rgb(row, x, y, c), colour)))


# ---- the rows
def logo():
    """MAKERUNA! over MAKENDO on the slanted face, in the original's flames; the 2, the red sides, the curl of fire and the
    eyes are the original's pixels, the eyes moved onto the E."""
    top, bottom, over = 24, 69, 9
    old = original("logo")
    pic = [list(row) for row in old]
    flame = {}  # the fill colour of each line, from the original
    for y in range(top, bottom):
        seen = Counter(rgb("logo", x, y, old[y][x]) for x in range(20, 140) if old[y][x])
        flame[y] = next(c for c, _ in seen.most_common() if c[0] > 200 and c[1] > 0 and c[2] < 60) if y < 67 else flame[66]

    def edges(y):
        v = (y - top) / (bottom - top)
        return 22 - 19 * v, 142 + 18 * v

    face = {(x, y) for y in range(top, bottom) for x in range(160) if edges(y)[0] <= x < edges(y)[1]}
    keep = {(x, y) for y in range(62, bottom) for x in range(50, 108)  # the points of the 2
            if (c := rgb("logo", x, y, old[y][x])) and old[y][x] and c[2] > 100}
    curl = {(x, y) for y in range(8, 25) for x in range(69, 81) if old[y][x] and rgb("logo", x, y, old[y][x])[0] > 200}
    eyes = {(x, y) for y in range(41, 53) for x in range(55, 90) if old[y][x] and min(rgb("logo", x, y, old[y][x])) > 80}
    put(pic, box(0, 8, 160, bottom), 0)
    put(pic, grown(face) & box(0, 8, 160, bottom), 1)
    # words on the unslanted face: (text, left, right, top, bottom) in 1/1000 of it
    big = Image.new("L", (1600, 980))
    for text, x0, x1, y0, y1 in WORDS:
        mask = ImageFont.truetype(ROOT / "fonts" / "Shojumaru-Regular.ttf", 300)
        a, b, c, d = map(int, mask.getbbox(text, stroke_width=4))
        im = Image.new("L", (c - a, d - b))
        ImageDraw.Draw(im).text((-a, -b), text, 255, font=mask, stroke_width=4)
        big.paste(im.resize((round((x1 - x0) * 1.6), round((y1 - y0) * 0.98))), (round(x0 * 1.6), round(y0 * 0.98)))
    ink = set()
    for x, y in face:
        left, right = edges(y)
        u, v = (x + 0.5 - left) / (right - left) * 1600, (y + 0.5 - top) / (bottom - top) * 980
        spot = big.crop((round(u) - 5, round(v) - 8, round(u) + 5, round(v) + 8)).resize((1, 1), Image.Resampling.BOX)
        if spot.getpixel((0, 0)) > 120:
            ink.add((x, y))
    ink |= {(x + y // 3, top + 1 + y) for y in (0, 1, 2, 3, 4, 5, 8, 9) for x in (133, 134, 135)}  # the "!"
    hollow = face - grown(ink)  # the red sides show between the letters, as in the original
    for x, y in hollow:
        if (x - 1, y) in face and (x + 1, y) in face:
            pic[y][x] = index("logo", x, y, (0xCD, 0, 0))
    for x, y in ink:
        pic[y][x] = index("logo", x, y, flame[y])
    for part, dx in ((curl, over), (eyes, over), (keep, 0)):
        put(pic, grown(shifted(part, dx, 0)) & box(0, 8, 160, bottom), 1)
        for x, y in part:
            pic[y][x + dx] = index("logo", x + dx, y, rgb("logo", x, y, old[y][x]))
    return pic


WORDS = [("MAKERUNA", 80, 880, 15, 270), ("M", 0, 150, 300, 985), ("A", 145, 275, 300, 985), ("K", 280, 400, 300, 985),
         ("E", 405, 625, 300, 985), ("N", 630, 745, 300, 985), ("D", 750, 868, 300, 985), ("O", 870, 1000, 300, 985)]


def card():
    """The crayon title: a letter in each of the original's colours, its darker half below; the 2 stays."""
    pic = original("card")
    put(pic, box(0, 0, 82, 16) | box(0, 16, 162, 48), 0)
    put(pic, points(lettering("Sniglet-Regular", "MAKERUNA!", 76, 12), 3, 2), 3)
    x = 3
    # D is green: it stands on the orange panel
    for c, width, (ink, shade) in zip("MAKENDO", (26, 23, 21, 18, 23, 22, 23), ((0xB, 0xC), (5, 6), (7, 8), (9, 0xA), (3, 4), (7, 8), (5, 6))):
        letter = points(lettering("Sniglet-Regular", c, width - 1, 26, 3), x, 18)
        put(pic, shifted(letter, 0, 2) | shifted(letter, 0, 1), shade)
        put(pic, letter, ink)
        x += width
    return pic


def tenasure():
    """BRAVO! on both sides of Hikari, in the 32 x 32 pixels each kanji had: all other tiles are on screen twice, mirrored.
    The rays under the old letters come from the same ray further out or in."""
    pic, letters = original("tenasure"), {6, 7}
    old = [list(row) for row in pic]
    gone = grown({(x, y) for y, row in enumerate(old) for x, c in enumerate(row) if c in letters})
    for x, y in gone & (box(16, 16, 48, 48) | box(112, 16, 144, 48)):
        dx, dy = x + 0.5 - 80, y + 0.5 - 54
        for k in range(1, 200):
            for f in (1 + k / 100, 1 - k / 200):
                i, j = math.floor(80 + dx * f), math.floor(54 + dy * f)
                if (i, j) not in gone and 0 <= i < 160 and 0 <= j < 96 and f > 0.2 and old[j][i] in (2, 3):
                    pic[y][x] = old[j][i]
                    break
            else:
                continue
            break
    for text, x in (("BRA", 17), ("VO!", 114)):
        ink = {p for n, c in enumerate(text)
               for p in points(stretched([[ch == "#" for ch in row] for row in BLOCK[c].split()], 1, sorted([*range(11)] * 2)), x + 10 * n, 21)}
        put(pic, grown(ink) & (box(16, 16, 48, 48) | box(112, 16, 144, 48)), 7)
        put(pic, ink, 6)
    return pic


BLOCK = {  # 9 wide, 11 rows, each drawn twice
    "B": "#######.. ########. ###...### ###...### ###..###. #######.. ###..###. ###...### ###...### ########. #######..",
    "R": "#######.. ########. ###...### ###...### ###..###. #######.. ######... ###.###.. ###..###. ###...### ###...###",
    "A": "...###... ..#####.. ..#####.. .###.###. .###.###. .###.###. ###...### ######### ######### ###...### ###...###",
    "V": "###...### ###...### ###...### ###...### .###.###. .###.###. .###.###. ..#####.. ..#####.. ...###... ...###...",
    "O": "..#####.. .#######. ###...### ###...### ###...### ###...### ###...### ###...### ###...### .#######. ..#####..",
    "!": "..####... ..####... ..####... ..####... ..####... ...##.... ...##.... ......... ......... ..####... ..####...",
}


def oshimai():
    pic = original("oshimai")
    put(pic, {(x, y) for y in range(80) for x in range(112)}, 0)
    ink = points(lettering("Sniglet-Regular", "The End", 104, 28, 6, 31), 2, 1)
    put(pic, shifted(ink, 4, 3) | shifted(ink, 3, 2) | shifted(ink, 2, 1) | shifted(ink, 1, 1), 1)
    put(pic, ink, 2)
    return pic


def bus():
    """HERO: the plate has room for four letters (the kana say Herorin, the brand of game 1's bus ad)."""
    pic = original("bus")
    plate = {(x, y) for y in range(19, 26) for x in range(13, 34) if pic[y][x] in (0xF, 0xE, 9, 8)}
    put(pic, {(x, y) for x, y in plate if pic[y][x] in (0xF, 0xE) or 17 - (y - 19) // 2 <= x < 33 - (y - 19) // 2}, 8)
    for x, y in points(pixel_text("HERO", CURTAIN | {"E": THIN["E"], "R": "##. #.# ##. #.# #.#"}, 7)):
        pic[19 + y][16 + x] = 0xF  # upright: leaning letters 3 pixels wide can't be read
    return pic


def oyoshi():
    """The neon sign (white tubes, cyan glow) and the same name on the curtain."""
    pic = original("oyoshi")
    put(pic, box(0, 11, 47, 26), 1)
    ink = points(pixel_text("OYOSHI", OYOSHI, 9, gap=4), 4, 14)
    put(pic, grown(ink), 0xC)
    put(pic, ink, 0xB)
    put(pic, {(x, y) for x, y in box(0, 32, 26, 39) if pic[y][x] in (0xB, 5, 4, 2, 3)}, 1)
    put(pic, points(pixel_text("OYOSHI", CURTAIN, 5), 2, 33), 0xB)
    return pic


OYOSHI = THIN | {"O": "#### #..# #..# #..# ####", "S": "#### #... #### ...# ####"}
CURTAIN = {"O": "### #.# #.# #.# ###", "Y": THIN["Y"], "S": "### #.. ### ..# ###", "H": "#.# #.# ### #.# #.#", "I": THIN["I"]}


def kani(row):
    pic, mask = original(row), pixel_text("CRAB HEAVEN", BOLD)
    put(pic, box(32, 12, 96, 20), 0xB)
    put(pic, points(mask, centre(mask, 32, 96), 12), 1)
    return pic


def kuimakuri():
    """GORGE, a letter a cell: the first and the fourth cell share their tiles, く in the original."""
    pic = original("kuimakuri")
    for n, c in enumerate("GORGE", 1):
        put(pic, {(x, y) for x, y in box(16 * n + 1, 11, 16 * n + 15, 22) if pic[y][x] in (1, 6)}, 0xB)
        ink = points(lettering("Anton-Regular", c, 9, 9, 0), 16 * n + 3, 12)
        put(pic, grown(ink), 6)
        put(pic, ink, 1)
    return pic


def poster(row, words, x0, x1):
    pic = original(row)
    put(pic, box(x0, 16, x1, 34), 2)
    for text, x in words:
        ink = points(pixel_text(text, POSTER, 11), x, 19)
        put(pic, shifted(ink, 1, 1), 7)
        put(pic, ink, 0xD)
    return pic


POSTER = THIN | {"E": "#### #... ###. #... ####"}


def board():
    """KEEP OUT! in the same red brush, reading down the tilted board."""
    pic = original("board")
    corners = [(25, 9), (44, 16), (23, 83), (4, 78)]
    inside = {(x, y) for y in range(96) for x in range(64)
              if all((b[0] - a[0]) * (y - a[1]) - (b[1] - a[1]) * (x - a[0]) > 0 for a, b in zip(corners, corners[1:] + corners[:1]))}
    for x, y in inside:
        if pic[y][x] in (1, 9, 0xA, 0xB, 6):
            pic[y][x] = 5 if (x * 7 + y * 3) % 11 else 4
    ink = points(lettering("Anton-Regular", "KEEP OUT!", 68, 13, 0, -106))
    dx = round(sum(x for x, _ in corners) / 4 - sum(x for x, _ in ink) / len(ink))
    dy = round(sum(y for _, y in corners) / 4 - sum(y for _, y in ink) / len(ink))
    put(pic, shifted(ink, dx, dy) & inside, 9)
    return pic


def crate():
    """ORA(NGES) on the tilted box, cut off by the picture's edge like the original's みか(ん)."""
    pic = original("crate")
    put(pic, {(x, y) for x, y in box(9, 8, 24, 24) | box(11, 6, 18, 8) if pic[y][x] in (1, 2, 3)}, 8)
    ink = {p for n, c in enumerate("ORA") for p in points(pixel_text(c, height=7), 10 + 5 * n, 8 + 2 * n)}
    put(pic, grown(ink), 1)
    put(pic, ink, 2)
    return pic


def book():
    """The cover's 5 pixel high kana can't be read with certainty and leave no room for a word: two gold title lines instead."""
    pic = original("book")
    for x, y in box(4, 2, 23, 9):
        if pic[y][x] in (8, 9):
            pic[y][x] = 0xE if x < 12 else 0xF
    put(pic, box(6, 4, 10, 5) | box(7, 6, 11, 7) | box(14, 4, 20, 5) | box(14, 6, 20, 7), 8)
    return pic


def notice():
    """The small board under GORGE: its 5 pixel high scribble can't be read, EAT suits the place."""
    pic = original("notice")
    red, board = pic[1][2], pic[0][8]
    put(pic, {(x, y) for y, line in enumerate(pic) for x, c in enumerate(line) if c == red}, board)
    put(pic, points(pixel_text("EAT", height=5), 3, 1), red)
    return pic


def sack(row, is_text, place):
    """TRASH on the bag Maririn hits with, below its name field. is_text(x, y): the green here is lettering, not the field's
    lines; place(u, v): where pixel u, v of the word goes."""
    pic, green = original(row), 14
    put(pic, {(x, y) for y, line in enumerate(pic) for x, c in enumerate(line) if c == green and is_text(x, y)},
        Counter(c for line in pic for c in line if c).most_common(1)[0][0])
    put(pic, {place(u, v) for u, v in points(pixel_text("TRASH", height=7))}, green)
    return pic


def plate(row, text, dx=0):
    """dx: FOE sits a pixel to the right, which packs smaller; the upper halves of both plates share a tight slot."""
    pic = original(row)
    for y in range(1, 15):
        pic[y][1:47] = [pic[y][1]] * 46
    mask = stretched(pixel_text(text, BOLD), 2, [0, 0, 1, 2, 3, 3, 4, 5, 6, 6])
    ink = points(mask, centre(mask, 0, 48) + dx, 3)
    put(pic, grown(ink) & box(1, 1, 47, 15), 1)
    put(pic, ink, 2)
    return pic


DRAW = {"logo": logo, "card": card, "tenasure": tenasure, "oshimai": oshimai, "bus": bus, "oyoshi": oyoshi,
        "kani": lambda: kani("kani"), "kani2": lambda: kani("kani2"), "kuimakuri": kuimakuri, "ranger": lambda: poster("ranger", [("RANGER", 1), ("SHOW", 36)], 0, 61),
        "makeranger": lambda: poster("makeranger", [("MAKE", 11),("RANGER", 33)], 3, 64), "board": board, "crate": crate, "book": book,
        "notice": notice,
        "sack_up": lambda: sack("sack_up", lambda x, y: y > 22, lambda u, v: (17 + u, 24 + v)),
        "sack_tilted": lambda: sack("sack_tilted", lambda x, y: y > 25.9 - .27 * (x - 10), lambda u, v: (13 + u + v // 4, 28 + v - round(.28 * u))),
        "sack_down": lambda: sack("sack_down", lambda x, y: x < 35 + .3 * (y - 9), lambda u, v: (33 + round(.3 * u) - v, 11 + u - v // 4)),
        "sack_down2": lambda: sack("sack_down2", lambda x, y: x < min(42, 33.5 + .5 * (y - 8.6)), lambda u, v: (33 + round(.3 * u) - v, 12 + u - v // 4)),
        "plate_1p": lambda: plate("plate_1p", "ME"), "plate_2p": lambda: plate("plate_2p", "FOE", 1)}

if __name__ == "__main__":
    for name in sys.argv[1:] or DRAW:
        new, old = DRAW[name](), original(name)
        text = "".join("".join("." if a == b else f"{a:x}" for a, b in zip(*lines)) + "\n" for lines in zip(new, old))
        (ART / f"{name}.txt").write_text(text, encoding="ascii", newline="\n")
        print(name, end=" ")
