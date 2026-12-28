import sys, json
from PIL import Image, ImageDraw
im = Image.open(sys.argv[1]).convert('RGB')
boxes = json.load(open(sys.argv[2]))
li = int(sys.argv[3]); outp = sys.argv[4]
bb = boxes[li-1]
y0 = min(b[1] for b in bb)-30; y1 = max(b[3] for b in bb)+60
crop = im.crop((150, y0, 2950, y1)).copy()
d = ImageDraw.Draw(crop)
for k,b in enumerate(bb):
    d.rectangle((b[0]-150, b[1]-y0, b[2]-150, b[3]-y0), outline=(255,0,0), width=3)
    d.text((b[0]-150+5, b[3]-y0+8), str(k), fill=(255,0,0))
crop = crop.resize((crop.width*2//3, crop.height*2//3))
crop.save(outp)
