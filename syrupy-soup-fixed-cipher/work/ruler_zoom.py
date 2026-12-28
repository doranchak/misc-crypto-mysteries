# High-zoom crops with fine x-ruler (original px) for manual glyph segmentation
from PIL import Image, ImageDraw, ImageFont
import sys
im = Image.open(sys.argv[1]); outdir = sys.argv[2]
f = ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial.ttf', 16)
# line y-ranges in original px
L = {'t1':(150,520),'t2':(480,760),'t3':(850,1140),'p1':(1200,1450),'p2':(1370,1650),'p3':(1590,1870),'p4':(1820,2110),'p5':(2060,2330),'p6':(2280,2570),'p7':(2480,2780)}
for k,(y0,y1) in L.items():
    for i, x0 in enumerate(range(180, 3000, 560)):
        x1 = x0 + 620
        c = im.crop((x0, y0, x1, y1)); sc = 2.0
        c = c.resize((int(c.width*sc), int(c.height*sc)))
        out = Image.new('RGB', (c.width, c.height+30), 'white'); out.paste(c, (0,30)); d = ImageDraw.Draw(out)
        for x in range(((x0+9)//10)*10, x1, 10):
            X = int((x-x0)*sc)
            h = 30 if x % 50 == 0 else 8
            d.line([(X,30-h if h<30 else 12),(X,30)], fill='red', width=2 if x%50==0 else 1)
            if x % 50 == 0: d.text((X+2,0), str(x), fill='red', font=f)
        out.save(f'{outdir}/z_{k}_{i}.jpg', quality=85)
