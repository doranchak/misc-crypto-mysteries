"""Draw img/thumb_source.png: the first 14 eye columns of East 1 and East 4 with each
triangle labelled by its decrypted character. Used by thumbnails/build_thumbnails.py."""
import os, sys
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.dirname(HERE))
import noita
from verify_solution import decrypt, ALPHA
SPR = [["....###....","..##...##..",".#...#...#.","#...###...#",".#...#...#.","..##...##..","....###...."],
       ["....###....","..##.#.##..",".#..###..#.","#....#....#",".#.......#.","..##...##..","....###...."],
       ["....###....","..##...##..",".#....#..#.","#....###..#",".#....#..#.","..##...##..","....###...."],
       ["....###....","..##...##..",".#.......#.","#....#....#",".#..###..#.","..##.#.##..","....###...."],
       ["....###....","..##...##..",".#..#....#.","#..###....#",".#..#....#.","..##...##..","....###...."]]
S, COLS, PX, PY = 6, 14, 12, 7
BG, EYE = (239, 231, 233), (22, 22, 22)
WASH = [(37, 125, 224, 70), (244, 114, 48, 80)]
lines = noita.load_lines(); M = noita.load()
W, H = 2 * 40 + (COLS * PX + 6) * S, 470
im = Image.new("RGBA", (W, H), BG + (255,))
mono = ImageFont.truetype("/System/Library/Fonts/Menlo.ttc", 30)
big = ImageFont.truetype("/System/Library/Fonts/Menlo.ttc", 27)
lab = ImageFont.truetype("/System/Library/Fonts/HelveticaNeue.ttc", 26)
y = 30
for name, title in [("E1", "East 1"), ("E4", "East 4")]:
    top, bot = lines[name][0][:COLS], lines[name][1][:COLS]
    pt = "".join(ALPHA[p] for p in decrypt(M[name]))
    ov = Image.new("RGBA", im.size, (0, 0, 0, 0)); od = ImageDraw.Draw(ov)
    d = ImageDraw.Draw(im)
    d.text((40, y), title, font=lab, fill=(82, 81, 78))
    y0 = y + 40
    ctr = lambda r, c: (40 + (c * PX + (6 if r else 0) + 5.5) * S, y0 + (r * PY + 3.5) * S)
    for m in range(9):
        if m % 2 == 0:
            i = 3 * m // 2; cells = [(0, i), (0, i + 1), (1, i)]
        else:
            i = 3 * (m - 1) // 2; cells = [(1, i + 2), (1, i + 1), (0, i + 2)]
        pts = [ctr(r, c) for r, c in cells]
        cx = sum(p[0] for p in pts) / 3; cy = sum(p[1] for p in pts) / 3
        grown = [(cx + (px - cx) * 1.3, cy + (py - cy) * 1.3) for px, py in pts]
        od.polygon(grown, fill=WASH[m % 2])
    im.alpha_composite(ov); d = ImageDraw.Draw(im)
    for r, row in enumerate([top, bot]):
        for c, ch in enumerate(row):
            g = SPR[int(ch)]; x0 = 40 + (c * PX + (6 if r else 0)) * S; yy = y0 + r * PY * S
            for yy2 in range(7):
                for xx in range(11):
                    if g[yy2][xx] == "#":
                        d.rectangle([x0 + xx * S, yy + yy2 * S, x0 + xx * S + S - 1, yy + yy2 * S + S - 1], fill=EYE)
    for m in range(9):
        if m % 2 == 0:
            i = 3 * m // 2; cells = [(0, i), (0, i + 1), (1, i)]
        else:
            i = 3 * (m - 1) // 2; cells = [(1, i + 2), (1, i + 1), (0, i + 2)]
        pts = [ctr(r, c) for r, c in cells]
        cx = sum(p[0] for p in pts) / 3; cy = sum(p[1] for p in pts) / 3
        ch = pt[m] if pt[m] != " " else "␣"
        d.text((cx, cy), ch, font=mono, fill=(11, 11, 11), anchor="mm", stroke_width=4, stroke_fill=BG)
    d.text((40, y0 + 2 * PY * S + 18), pt[:46] + "…", font=big, fill=(11, 11, 11))
    y = y0 + 2 * PY * S + 80
im.convert("RGB").save(os.path.join(os.path.dirname(os.path.dirname(HERE)), "img", "thumb_source.png"))
print(im.size, y)
