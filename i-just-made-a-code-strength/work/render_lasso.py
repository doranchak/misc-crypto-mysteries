# Render merged LASSO atoms (per-line json) as clean image; compare with observed per line.
import sys, json
from PIL import Image, ImageDraw, ImageOps
res = json.load(open(sys.argv[1])); thumb = sys.argv[2]; outdir = sys.argv[3]
Z = 18; s = 5.4
NORM = {'T':0.5,'B':0.45,'M':0.45,'V':0.55,'D':1.0,'U':1.0,'Pb+':0.75,'Pb':0.75,'Pt':0.95,'Pt-':0.6,'Pm':0.95}
DOTY = {'Pt-': -0.6, 'Pt': 0.0, 'Pm': s/2, 'Pb': s, 'Pb+': s+0.6}
obs = ImageOps.autocontrast(Image.open(thumb).convert('L'), cutoff=0.5)
for li, atoms in res.items():
    li = int(li); Y = atoms[0]['y'] if atoms else 0
    y0, y1 = int(Y)-3, int(Y)+9
    for h, (x0, x1) in enumerate([(2, 72), (66, 138)]):
        top = obs.crop((x0, y0, x1, y1)).resize(((x1-x0)*Z, (y1-y0)*Z), Image.BICUBIC).convert('RGB')
        bot = Image.new('RGB', top.size, (247, 247, 242)); dr = ImageDraw.Draw(bot)
        P = lambda x, y: ((x-x0)*Z, (y-y0)*Z)
        for a in sorted(atoms, key=lambda a: a['c']/NORM.get(a['t'],1)):
            t = a['t']; x = a['x']; c = a['c']/NORM.get(t, 1.0)
            g = int(max(0, min(210, 255*(1-c))))
            col = (g, g, g) if c >= 0.5 else (235, 110, 110)
            W = max(2, int(Z*0.45))
            if t == 'T': dr.line([P(x, Y), P(x+s, Y)], fill=col, width=W)
            elif t == 'M': dr.line([P(x, Y+s/2), P(x+s, Y+s/2)], fill=col, width=W)
            elif t == 'B': dr.line([P(x, Y+s), P(x+s, Y+s)], fill=col, width=W)
            elif t == 'V': dr.line([P(x, Y), P(x, Y+s)], fill=col, width=W)
            elif t == 'D': dr.line([P(x, Y), P(x+s, Y+s)], fill=col, width=W)
            elif t == 'U': dr.line([P(x, Y+s), P(x+s, Y)], fill=col, width=W)
            else:
                X, YY = P(x, Y+DOTY[t]); R = Z*0.7
                dr.ellipse([X-R, YY-R, X+R, YY+R], fill=col)
        c = Image.new('RGB', (top.width, top.height*2+14), (255, 255, 255))
        c.paste(top, (0, 0)); c.paste(bot, (0, top.height+14))
        d2 = ImageDraw.Draw(c)
        for X in range(x0, x1+1, 5):
            d2.line([((X-x0)*Z, top.height), ((X-x0)*Z, top.height+14)], fill=(0, 0, 255))
            d2.text(((X-x0)*Z+2, top.height+1), str(X), fill=(0, 0, 255))
        c.save(f'{outdir}/S{li}{"ab"[h]}.png')
