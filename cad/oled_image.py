"""Draws the 128x32 screen content, one image pixel per OLED pixel."""
from pathlib import Path
from PIL import Image, ImageDraw

img = Image.new("L", (128, 32), 0)
GLYPHS = {   # 5x7 pixel font, one string per row
    "T": "##### ..#.. ..#.. ..#.. ..#.. ..#.. ..#..", "O": ".###. #...# #...# #...# #...# #...# .###.",
    "D": "####. #...# #...# #...# #...# #...# ####.", "A": ".###. #...# #...# ##### #...# #...# #...#",
    "Y": "#...# #...# .#.#. ..#.. ..#.. ..#.. ..#..", "0": ".###. #...# #..## #.#.# ##..# #...# .###.",
    "1": "..#.. .##.. ..#.. ..#.. ..#.. ..#.. .###.", "3": ".###. #...# ....# ..##. ....# #...# .###.",
    "4": "...#. ..##. .#.#. #..#. ##### ...#. ...#.", "7": "##### ....# ...#. ..#.. ..#.. ..#.. ..#..",
    ":": ". . # . # . ."}


def text(s, x, y, k=1, fill=255):
    for ch in s:
        rows = GLYPHS[ch].split()
        for j, row in enumerate(rows):
            for i, v in enumerate(row):
                if v == "#":
                    img.paste(fill, (x + i * k, y + j * k, x + (i + 1) * k, y + (j + 1) * k))
        x += (len(rows[0]) + 1) * k


d = ImageDraw.Draw(img)
text("TODAY", 2, 1, 2)
text("0:01:37", 2, 23)
d.rounded_rectangle((48, 21, 62, 31), 2, fill=255)
text("04", 50, 23, 1, 0)
for i, h in enumerate((4, 9, 14, 7, 18, 24, 13, 20, 28, 17, 10, 22, 15, 6, 11, 5)):
    d.rectangle((78 + i * 3, 16 - h // 2, 79 + i * 3, 16 + h // 2), fill=255)
img.save(Path(__file__).resolve().parent.parent / "out" / "render" / "oled.png")
