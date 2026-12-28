# Make 20x zoom crops of each thumbnail line (two halves) with the cell grid ticks.
import sys
from PIL import Image, ImageOps, ImageDraw
src, outdir = sys.argv[1], sys.argv[2]
Z = 20
im = ImageOps.autocontrast(Image.open(src).convert('L'), cutoff=0.5)
bands = [(2,13),(12,24),(23,34),(33,45),(43,55),(54,65),(64,76)]
for i,(y0,y1) in enumerate(bands):
    for h,(x0,x1) in enumerate([(2,72),(66,138)]):
        c = im.crop((x0,y0,x1,y1)).resize(((x1-x0)*Z,(y1-y0)*Z), Image.BICUBIC).convert('RGB')
        dr = ImageDraw.Draw(c)
        for k in range(21):
            x = 5.5 + k*6.75
            if x0 <= x <= x1:
                X = (x - x0 + 0.5)*Z
                dr.line([X,0,X,8], fill=(255,0,0), width=2)
                dr.text((X+2,0), str(k), fill=(255,0,0))
        c.save(f'{outdir}/L{i+1}{"ab"[h]}.png')
