"""Cut glyph crops from both photos and make the overview images used by the report.

Inputs:  src/5867cao4m1a11.jpg (Reddit photo; download from https://i.redd.it/5867cao4m1a11.jpg, not kept in the repo), src/transcription.json,
         results/homography.json (Reddit -> Barnes), BARNES_ORIG (path to the full-size
         Barnes photo, kept outside the repo because it is 9 MB).
Outputs: src/crops/<id>_r.jpg and <id>_b.jpg (one pair per glyph),
         src/barnes_A206_1600.jpg (the Barnes photo scaled down),
         src/inscription_reddit.jpg, src/inscription_barnes.jpg (the text band of each photo),
         results/boxes_check_reddit.jpg, results/boxes_check_barnes.jpg (boxes drawn for checking),
         results/crop_index.json (where each crop sits, for the visualizer).
Usage: python3.11 make_crops.py BARNES_ORIG
"""
import json, os, sys
import numpy as np, cv2
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
barnes_path = sys.argv[1]
T = json.load(open(os.path.join(ROOT, 'src', 'transcription.json')))
H = np.array(json.load(open(os.path.join(ROOT, 'results', 'homography.json')))['H_reddit_to_barnes'])
R = Image.open(os.path.join(ROOT, 'src', '5867cao4m1a11.jpg')).convert('RGB')
B = Image.open(barnes_path).convert('RGB')
os.makedirs(os.path.join(ROOT, 'src', 'crops'), exist_ok=True)

def map_box(b):
    x0, y0, x1, y1 = b
    pts = np.float32([[x0, y0], [x1, y0], [x1, y1], [x0, y1]]).reshape(-1, 1, 2)
    q = cv2.perspectiveTransform(pts, H).reshape(-1, 2)
    return [int(q[:, 0].min()), int(q[:, 1].min()), int(q[:, 0].max()), int(q[:, 1].max())]

def crop_fixed(img, box, pad, size):
    x0, y0, x1, y1 = box
    c = img.crop((x0 - pad, y0 - pad, x1 + pad, y1 + pad))
    c.thumbnail((size, size), Image.LANCZOS)
    return c

index = {}
for g in T['glyphs']:
    rb = g['box']; bb = map_box(rb)
    cr = crop_fixed(R, rb, 12, 150); cb = crop_fixed(B, bb, 14, 150)
    cr.save(os.path.join(ROOT, 'src', 'crops', g['id'] + '_r.jpg'), quality=85)
    cb.save(os.path.join(ROOT, 'src', 'crops', g['id'] + '_b.jpg'), quality=85)
    index[g['id']] = dict(reddit_box=rb, barnes_box=bb)

# text band images (with boxes stored relative to them, for the hover visualizer)
BAND_R = (600, 600, 2340, 1720)
band_r = R.crop(BAND_R)
s_r = 1200 / band_r.width
band_r = band_r.resize((1200, int(band_r.height * s_r)), Image.LANCZOS)
band_r.save(os.path.join(ROOT, 'src', 'inscription_reddit.jpg'), quality=86)
xs = []
for g in T['glyphs']:
    xs.append(map_box(g['box']))
xs = np.array(xs)
BAND_B = (int(xs[:, 0].min()) - 60, int(xs[:, 1].min()) - 40, int(xs[:, 2].max()) + 60, int(xs[:, 3].max()) + 40)
band_b = B.crop(BAND_B)
s_b = 1200 / band_b.width
band_b = band_b.resize((1200, int(band_b.height * s_b)), Image.LANCZOS)
band_b.save(os.path.join(ROOT, 'src', 'inscription_barnes.jpg'), quality=86)
for g in T['glyphs']:
    rb = index[g['id']]['reddit_box']; bb = index[g['id']]['barnes_box']
    index[g['id']]['band_r'] = [round((rb[0] - BAND_R[0]) * s_r, 1), round((rb[1] - BAND_R[1]) * s_r, 1),
                                round((rb[2] - BAND_R[0]) * s_r, 1), round((rb[3] - BAND_R[1]) * s_r, 1)]
    index[g['id']]['band_b'] = [round((bb[0] - BAND_B[0]) * s_b, 1), round((bb[1] - BAND_B[1]) * s_b, 1),
                                round((bb[2] - BAND_B[0]) * s_b, 1), round((bb[3] - BAND_B[1]) * s_b, 1)]
json.dump(dict(band_reddit=dict(crop=BAND_R, scale=s_r, size=band_r.size),
               band_barnes=dict(crop=BAND_B, scale=s_b, size=band_b.size), glyphs=index),
          open(os.path.join(ROOT, 'results', 'crop_index.json'), 'w'), indent=1)

# box check images
for img, key, name in [(band_r, 'band_r', 'boxes_check_reddit.jpg'), (band_b, 'band_b', 'boxes_check_barnes.jpg')]:
    im = img.copy(); d = ImageDraw.Draw(im)
    for g in T['glyphs']:
        x0, y0, x1, y1 = index[g['id']][key]
        col = {'sure': (0, 200, 0), 'likely': (255, 160, 0), 'doubtful': (255, 0, 0)}[g['certainty']]
        d.rectangle([x0, y0, x1, y1], outline=col, width=2)
    im.save(os.path.join(ROOT, 'results', name), quality=80)

# whole Barnes photo, scaled to 1600 px wide (public domain per the Barnes collection site)
b2 = B.copy(); b2.thumbnail((1600, 1600), Image.LANCZOS)
b2.save(os.path.join(ROOT, 'src', 'barnes_A206_1600.jpg'), quality=85)
print('crops:', len(index), 'band_r', band_r.size, 'band_b', band_b.size)
