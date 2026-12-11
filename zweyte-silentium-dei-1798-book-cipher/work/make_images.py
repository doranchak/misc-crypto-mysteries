"""Build the report images from the Yale IIIF downloads.

usage: python3.11 -I work/make_images.py <dir with full_<canvas>.jpg (full-res IIIF, not kept in the repo)> <spreads dir (2600px)> <outdir img/>
Canvases: 1436106 pp.18-19, 1436107 pp.20-21, 1436109 pp.24-25, 1436127 pp.60-61,
1436134 pp.74-75, 1436138 pp.82-83.  (Yale Digital Collections OID 10187248, Mellon MS 136)
"""
import os, sys
from PIL import Image

full, spreads, out = sys.argv[1:4]
os.makedirs(os.path.join(out, 'lines'), exist_ok=True)

def F(c):
    return Image.open(os.path.join(full, 'full_%d.jpg' % c))

def save(im, name, width=None, q=86):
    if width and im.width > width:
        im = im.resize((width, round(im.height * width / im.width)), Image.LANCZOS)
    im.convert('RGB').save(os.path.join(out, name), quality=q)
    print(name, im.size)

# p.24 whole cipher block and its 24 line strips
p24 = F(1436109).crop((700, 480, 2730, 3060))
save(p24, 'p24_cipher_page.jpg', 1400)
C = [101, 202, 303, 405, 504, 601, 701, 794, 895, 996, 1095, 1192, 1291, 1391,
     1488, 1590, 1690, 1790, 1895, 2011, 2125, 2232, 2336, 2426]
for i, c in enumerate(C, 1):
    save(p24.crop((0, max(0, c - 62), p24.width, min(p24.height, c + 58))), 'lines/p24_%02d.jpg' % i, 1400, 80)
# p.83 key figure + ligature table
save(F(1436138).crop((3150, 230, 4760, 1260)), 'p83_key.jpg', 1300)
# spreads (context)
for c, name in [(1436109, 'spread_p24_25.jpg'),
                (1436107, 'spread_p20_21.jpg'), (1436106, 'spread_p18_19.jpg'),
                (1436108, 'spread_p22_23.jpg')]:
    save(Image.open(os.path.join(spreads, '%d.jpg' % c)), name, 1300, 80)
# short passages
s = 5310 / 1300
save(F(1436134).crop((int(670 * s), int(115 * s), int(1150 * s), int(255 * s))), 'p75_cipher_a.jpg', 1300)
save(F(1436134).crop((int(670 * s), int(560 * s), int(1150 * s), int(700 * s))), 'p75_cipher_b.jpg', 1300)
save(F(1436127).crop((int(290 * s), int(615 * s), int(660 * s), int(680 * s))), 'p60_passage.jpg', 1100)
save(F(1436127).crop((int(900 * s), int(390 * s), int(1140 * s), int(450 * s))), 'p61_passage.jpg', 900)
# clear twin of the legend, p.20 (No. 12 sign) and plate items p.21
p20 = F(1436107)

save(p20.crop((int(650 * 5242 / 1300), int(560 * 5242 / 1300), int(1100 * 5242 / 1300), int(720 * 5242 / 1300))), 'p21_plate_items.jpg', 1100)
