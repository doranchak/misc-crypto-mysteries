"""Cut the figures for the report from the archive.org page images, highlighting the words that the
editor printed in italics (= cipher in the manuscript).  Usage:  python3 -I work/figures.py
Inputs : img/pages/p<page>.jpg (work/fetch_sources.sh), results/abbyy_lines.json (work/abbyy_lines.py)
Outputs: img/*.png
"""
import json, os, re
from PIL import Image, ImageDraw, ImageFont

d = json.load(open(os.path.join('results', 'abbyy_lines.json')))
bypage = {v['page']: v['lines'] for v in d.values()}
YEL = (255, 214, 0, 110)
BLUE = (37, 125, 224, 70)

def page(p):
    return Image.open(os.path.join('img', 'pages', 'p%d.jpg' % p)).convert('RGBA')

def line_y(p, pat, n=0):
    hits = [box for box, segs in bypage[p] if re.search(pat, ''.join(s[0] for s in segs))]
    return hits[n]

def highlight(im, p, y0, y1, pat, colour=YEL, all_italic=False):
    ov = Image.new('RGBA', im.size, (0, 0, 0, 0))
    dr = ImageDraw.Draw(ov)
    for box, segs in bypage[p]:
        if box[1] < y0 or box[3] > y1:
            continue
        for txt, it, b in segs:
            if it and b and txt.strip() and (all_italic or re.search(pat, txt)):
                if re.search(r'alias|alicts|Extract|Corresp|italics|pages|\[', txt):
                    continue
                dr.rectangle([b[0] - 4, b[1] - 4, b[2] + 4, b[3] + 5], fill=colour if re.search(pat, txt) else BLUE)
    return Image.alpha_composite(im, ov)

def crop_save(im, box, name, scale=1.0):
    c = im.crop(box).convert('RGB')
    if scale != 1.0:
        c = c.resize((int(c.size[0] * scale), int(c.size[1] * scale)), Image.LANCZOS)
    if name.endswith('.jpg'):
        c.save(os.path.join('img', name), quality=85, optimize=True)
    else:
        c.save(os.path.join('img', name), optimize=True)
    return c

TERMS = r"King of Spain|Ferrol"
# 1. the catalogued letter, p. 41
y0 = line_y(41, r'April 21')[1] - 14
y1 = line_y(41, r'undeciph')[3] + 16
im = highlight(page(41), 41, y0, y1, TERMS)
entry = crop_save(im, (120, y0, 1650, y1), 'p41_entry.jpg')
ky = line_y(41, r"King of Spain")
crop_save(im, (340, ky[1] - 52, 1650, ky[3] + 52), 'p41_cipher_line.jpg')
crop_save(page(41).convert('RGB'), (0, 0, 1766, 2731), 'p41_page.jpg', 0.6)

# 2. sibling letters (contemporary decipherment): same items in italics; other cipher words lightly blue
for p, a, b, name in [(25, r'has been great', r'against all', 'sib_p25_feb1598.jpg'),
                      (33, r'Cecil\]\.', r'were at two', 'sib_p33_mar1598.jpg'),
                      (71, r'conspiracy', r'Corresp|italics are in', 'sib_p71_jul1598.jpg'),
                      (91, r'Brook has been', r'and pi|munition', 'sib_p91_sep1598.jpg')]:
    ya = line_y(p, a)[1] - 10
    hits_b = [box for box, segs in bypage[p] if box[1] > ya and re.search(b, ''.join(s[0] for s in segs))]
    yb = hits_b[0][3] + 12
    im2 = highlight(page(p), p, ya, yb, TERMS, all_italic=True)
    crop_save(im2, (330, ya, 1650, yb), name)

# 3. the editor's conventions: unreadable cipher -> numbers / asterisks; read-but-undeciphered -> italics
for p, a, b, name in [(105, r'to do me harm', r'numbers are ciphers', 'conv_p105_numbers.jpg'),
                      (251, r'determined to leave', r'ciphered', 'conv_p251_asterisks.jpg'),
                      (495, r'him I thought Smith', r'undeciphered, as', 'conv_p495_italics.jpg'),
                      (258, r'news came that the Canaries', r'a key in the cipher', 'conv_p258_key110.jpg')]:
    ya = line_y(p, a)[1] - 10
    hits_b = [box for box, segs in bypage[p] if box[1] >= ya and re.search(b, ''.join(s[0] for s in segs))]
    yb = hits_b[0][3] + 14
    crop_save(page(p), (330, ya, 1650, yb), name)

# 4. thumbnail panel (about 3:2): entry crop + caption strip
W = 1500
e = entry.resize((W, int(entry.size[1] * W / entry.size[0])), Image.LANCZOS)
cap_h = 150
e = e.crop((0, 0, W, 1000 - cap_h))          # header + first 17 lines (the cipher line is the 10th)
panel = Image.new('RGB', (W, e.size[1] + cap_h), (252, 252, 251))
panel.paste(e, (0, 0))
dr = ImageDraw.Draw(panel)
try:
    f1 = ImageFont.truetype('/System/Library/Fonts/Supplemental/Georgia Bold.ttf', 44)
    f2 = ImageFont.truetype('/System/Library/Fonts/Supplemental/Georgia.ttf', 30)
except OSError:
    f1 = f2 = ImageFont.load_default()
dr.rectangle([0, e.size[1], W, e.size[1] + cap_h], fill=(30, 30, 28))
dr.text((28, e.size[1] + 18), "Cipher words = “King of Spain’s”, “Ferrol”", font=f1, fill=(255, 214, 0))
dr.text((28, e.size[1] + 82), 'already read by the editor (M. A. E. Green, CSP Dom. 1869, p. 41) - TNA SP 94/6 f. 44',
        font=f2, fill=(235, 235, 230))
panel.quantize(colors=128, method=Image.Quantize.MEDIANCUT).save(os.path.join('img', 'thumb_panel.png'), optimize=True)
print('thumb_panel', panel.size)
for f in sorted(os.listdir('img')):
    if f.endswith(('.png', '.jpg')):
        print(f, Image.open(os.path.join('img', f)).size)
