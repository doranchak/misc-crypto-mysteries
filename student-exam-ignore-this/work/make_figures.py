"""Figures for the report: h-chain words and the repeated stock words, cut from the 1080 px image."""
import sys, json
from PIL import Image, ImageOps, ImageDraw, ImageFont
img, boxes, outdir = sys.argv[1:4]
im = Image.open(img).convert('L')
data = json.load(open(boxes))
try: F = ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial.ttf', 16)
except Exception: F = None
def crop(line, wi, pad=4, scale=3):
    b = data[line-1]['boxes'][wi-1]
    c = im.crop((b[0]-pad, b[2]-pad, b[1]+pad, b[3]+pad))
    c = ImageOps.autocontrast(c, cutoff=1)
    return c.resize((c.width*scale, c.height*scale), Image.LANCZOS), data[line-1]['tokens'][wi-1]
def sheet(items, out, scale=3, label=True):
    cs = [(crop(l, w, scale=scale), (l, w)) for l, w in items]
    W = max(c[0][0].width for c in cs) + 20
    H = sum(c[0][0].height + (24 if label else 6) for c in cs) + 10
    S = Image.new('L', (W, H), 255); d = ImageDraw.Draw(S); y = 5
    for (c, tok), (l, w) in cs:
        if label:
            d.text((10, y), f'line {l}, word {w}:  {tok}', fill=0, font=F); y += 22
        S.paste(c, (10, y)); y += c.height + 4
    S.save(out)
# words with long chains of the looped "h" glyph
sheet([(1, 7), (10, 3), (15, 7), (6, 7), (27, 1)], f'{outdir}/h_chains.png')
# every token of the commonest "word"
occ = {}
for L in data:
    for j, t in enumerate(L['tokens']):
        occ.setdefault(t.strip('.,-'), []).append((L['line'], j+1))
def grid(tok, out, cols=6, scale=2):
    cs = [crop(l, w, scale=scale)[0] for l, w in occ[tok]]
    cw = max(c.width for c in cs) + 10; ch = max(c.height for c in cs) + 22
    rows = (len(cs) + cols - 1) // cols
    S = Image.new('L', (cw*min(cols, len(cs)), ch*rows), 255); d = ImageDraw.Draw(S)
    for i, (c, (l, w)) in enumerate(zip(cs, occ[tok])):
        x, y = (i % cols)*cw, (i // cols)*ch
        d.text((x+4, y+2), f'L{l}.{w}', fill=0, font=F); S.paste(c, (x+4, y+20))
    S.save(out)
    print(tok, len(cs))
grid('2Nz', f'{outdir}/word_2Nz.png')
grid('oTH', f'{outdir}/word_oTH.png')
grid('huRen', f'{outdir}/word_huRen.png')
