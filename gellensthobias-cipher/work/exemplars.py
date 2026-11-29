"""Crop one exemplar per glyph class (approximate original-image x ranges) into a labelled sheet."""
import sys, json
from PIL import Image, ImageDraw, ImageFont
import gallery
EX = [  # label, code, line, x0, x1
 ('X', 'X', 'L18', 240, 335), ('M (tall double peak)', 'h', 'L13', 1515, 1575), ('ʀ (knotted stem)', 'k', 'L13', 1445, 1495),
 ('Ω', 'W', 'L02', 1180, 1245), ('Ɪ (I-beam)', 'T', 'L05', 1235, 1305), ('Π', 'P', 'L07', 250, 335),
 ('≺', 'K', 'L20', 395, 495), ('∂', 'd', 'T2', 1330, 1395), ('e', 'e', 'L03', 895, 955), ('a / loop', 'a', 'L03', 985, 1035),
 ('x (ɔc)', 'x', 'L03', 950, 995), ('ι (lone)', 'i', 'L13', 925, 980), ('ı̇ (dotted)', "i'", 'L08', 975, 1030),
 ('λ', 'L', 'L05', 1395, 1465), ('6', 'b', 'L03', 1445, 1505), ('J', 'J', 'L18', 850, 905), ('Ӿ', 'Z', 'T2', 290, 355),
 ('∩ hump', 'n', 'L03', 265, 335), ('∪ cup', 'u', 'L01', 405, 460), ('ɾ hook', 'r', 'L20', 240, 305), ('ɔ', 'c', 'L06', 915, 965),
 ('| stop', '|', 'L04', 1490, 1530)]
out = sys.argv[1]
tiles = []
for lab, code, ln, x0, x1 in EX:
    im = gallery.crop(ln, x0, x1, 1.3)
    t = Image.new('RGB', (170, im.size[1] + 26), 'white'); t.paste(im.resize((min(170, im.size[0]), im.size[1])), (0, 0))
    d = ImageDraw.Draw(t); d.text((3, im.size[1] + 4), f'{code}  {lab}', fill=(0, 0, 0))
    tiles.append(t)
cols = 6; rows = (len(tiles) + cols - 1) // cols; h = max(t.size[1] for t in tiles)
sheet = Image.new('RGB', (cols * 172, rows * (h + 2)), 'white')
for i, t in enumerate(tiles): sheet.paste(t, ((i % cols) * 172, (i // cols) * (h + 2)))
sheet.save(out); print(sheet.size)
