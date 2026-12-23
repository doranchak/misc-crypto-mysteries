"""Draw word boxes on the photo and cut word crops for the report (img/)."""
import sys, os, json
from PIL import Image, ImageDraw
here = os.path.dirname(os.path.abspath(__file__))
root = os.path.join(here, '..')
T = json.load(open(os.path.join(root, 'results', 'transcription.json')))
im = Image.open(os.path.join(root, 'src', 'schmeh', 'Gelotti-Cryptogram-3.jpg')).convert('RGB')
os.makedirs(os.path.join(root, 'img', 'words'), exist_ok=True)
ov = im.copy(); d = ImageDraw.Draw(ov)
for k, w in enumerate(T['words']):
    x0, y0, x1, y1 = w['box']
    d.rectangle(w['box'], outline=(220, 30, 30), width=2)
    d.text((x0 + 2, y1 + 1), w['word'], fill=(0, 0, 200))
    c = im.crop((x0 - 4, y0 - 4, x1 + 4, y1 + 4))
    s = 2
    c = c.resize((c.width * s, c.height * s), Image.LANCZOS)
    c.save(os.path.join(root, 'img', 'words', f'w{k:02d}.jpg'), quality=88)
ov.save(sys.argv[1] if len(sys.argv) > 1 else os.path.join(root, 'img', 'boxes.jpg'), quality=88)
