"""Cut one exemplar image per sign from the page photos (original-pixel boxes)."""
import json, numpy as np
from PIL import Image, ImageOps, ImageFilter, ImageDraw
BOX = {  # name: (page, x0, y0, x1, y1, letter, look-alike)
    'a':  (1, 1690, 600, 1895, 745, 'a', '92'),
    'e':  (1, 575, 640, 665, 765, 'e', '9'),
    'e3': (3, 1145, 1215, 1240, 1370, 'e', 'ɜ'),
    'i':  (2, 2455, 2755, 2575, 2910, 'i', '4'),
    'i2': (3, 2225, 2600, 2345, 2735, 'i', 'ⱡ'),
    'y':  (1, 2055, 905, 2150, 1015, 'y', 'Ⅲ'),
    's':  (1, 1145, 930, 1235, 1045, 's', 'Ⅶ'),
    'u':  (1, 695, 650, 765, 765, 'u/v', 'V'),
    'w':  (1, 1755, 920, 1850, 1020, 'w', 'VV'),
    'w2': (1, 1420, 1965, 1540, 2045, 'w', 'ʟʟ'),
    'n':  (1, 755, 950, 840, 1060, 'n', 'x'),
    'n2': (1, 1640, 920, 1745, 1025, 'n', 'X'),
    'g':  (2, 1670, 2760, 1775, 2870, 'g', 'ẋ'),
    'd':  (1, 465, 650, 565, 775, 'd', 'D'),
    'l':  (1, 915, 630, 1085, 775, 'l', 'ȥ'),
    'b':  (1, 2085, 590, 2170, 710, 'b', 'ᑭ'),
    'k':  (1, 1430, 615, 1540, 815, 'k', 'Ʒ'),
    'c':  (1, 1555, 615, 1630, 740, 'c', 'ʒ'),
    'm':  (1, 2220, 885, 2335, 1030, 'm', '3'),
    'o':  (1, 1850, 915, 1965, 1015, 'o', 'ш'),
    't':  (1, 1005, 945, 1095, 1065, 't', 'ṡ'),
    'h':  (2, 2095, 2765, 2210, 2890, 'h', '⊟'),
    'r':  (2, 785, 2750, 910, 2830, 'r', '⊖'),
    'f':  (2, 1115, 2725, 1305, 2925, 'f', 'Ⴛ'),
    'p':  (2, 1930, 1565, 2045, 1690, 'p', 'Ƶ'),
    'num11': (3, 950, 1765, 1200, 1905, '11', '፲፩'),
    'num19': (3, 1715, 1730, 1990, 1870, '19', '𓐂𓎆'),
}
pages = {}
meta = {}
for name, (p, x0, y0, x1, y1, letter, look) in BOX.items():
    if p not in pages:
        pages[p] = ImageOps.exif_transpose(Image.open(f'images/page{p}.jpg')).convert('L')
    c = pages[p].crop((x0, y0, x1, y1))
    a = np.asarray(c).astype(float)
    bg = np.asarray(c.filter(ImageFilter.GaussianBlur(18))).astype(float)
    ink = np.clip((bg - a) * 3.2, 0, 255)          # pencil darkness above local paper
    out = Image.fromarray((255 - ink).astype('uint8'))
    h = 96
    out = out.resize((max(1, round(out.width * h / out.height)), h), Image.LANCZOS)
    out.save(f'glyphs/{name}.png')
    meta[name] = dict(page=p, box=[x0, y0, x1, y1], letter=letter, look=look, w=out.width, h=h)
json.dump(meta, open('glyphs/glyphs.json', 'w'), ensure_ascii=False, indent=1)
# contact sheet for checking
W = sum(m['w'] for m in meta.values()) + 10 * len(meta)
sheet = Image.new('L', (min(W, 2400), 130 * ((W // 2400) + 1)), 255)
x = y = 0
d = ImageDraw.Draw(sheet)
for name, m in meta.items():
    g = Image.open(f'glyphs/{name}.png')
    if x + g.width > 2400:
        x, y = 0, y + 130
    sheet.paste(g, (x, y)); d.text((x, y + 100), name, fill=0); x += g.width + 10
sheet.save('/private/tmp/claude-501/-Users-doranchak-projects-github-misc-crypto-mysteries/12bacb81-efaf-4bfd-826d-d81650e9d41b/scratchpad/sheet.png')
print('ok', len(meta))
