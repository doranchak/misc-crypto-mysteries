# Line crops with an x-ruler in original-pixel coordinates, to read word boxes by eye
from PIL import Image, ImageDraw
import sys
im = Image.open(sys.argv[1]); outdir = sys.argv[2]
s = 4032/1400
lines = {'t1':(55,180),'t2':(165,250),'t3':(295,395),'p1':(415,500),'p2':(475,562),'p3':(555,638),'p4':(635,722),'p5':(715,802),'p6':(790,882),'p7':(860,952)}
for k,(a,b) in lines.items():
    for half,(x0,x1) in enumerate([(200,1650),(1550,3000)]):
        c = im.crop((x0, int(a*s), x1, int(b*s)))
        W, H = c.size
        out = Image.new('RGB', (W, H+40), 'white'); out.paste(c, (0,40)); d = ImageDraw.Draw(out)
        for x in range(((x0+49)//50)*50, x1, 50):
            X = x - x0
            d.line([(X,25 if x%100 else 10),(X,40)], fill='red', width=3)
            if x % 100 == 0: d.text((X+3,0), str(x), fill='red')
        out = out.resize((1450, int((H+40)*1450/W)))
        out.save(f'{outdir}/r_{k}_{half}.jpg')
