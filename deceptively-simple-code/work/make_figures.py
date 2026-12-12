# Draw the hidden ZULU layer (generation 0) over the posted image, plus grid lines.
import json, sys
from PIL import Image, ImageDraw
src, pre_json, out = sys.argv[1], sys.argv[2], sys.argv[3]
im = Image.open(src).convert('RGBA'); W, H = im.size
P = json.load(open(pre_json))
cw, rh = W/17, H/7
ov = Image.new('RGBA', im.size, (0,0,0,0)); d = ImageDraw.Draw(ov)
for r in range(7):
    for c in range(17):
        x0, y0, x1, y1 = c*cw, r*rh, (c+1)*cw, (r+1)*rh
        d.rectangle([x0, y0, x1, y1], outline=(255,255,255,70), width=1)
        if P[r][c]:
            d.rectangle([x0+14, y0+14, x1-14, y1-14], fill=(255,214,10,200), outline=(60,40,0,255), width=3)
Image.alpha_composite(im, ov).convert('RGB').save(out)
print('saved', out)
