"""Composite for image verification: each printed line from the scan (top) and the reprint photo (below), with transcription."""
import os
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); IMG = os.path.join(HERE, '..', 'img')
scan = Image.open(os.path.join(IMG, 'storch1875_p13_preisaufgabe_scan.png')).convert('RGB')
photo = Image.open(os.path.join(IMG, 'storch1875_p13_preisaufgabe_reprint_photo.jpg')).convert('RGB')
srows = [(347, 370), (378, 401), (409, 431), (440, 463), (475, 488)]
prows = [(344, 367), (373, 394), (402, 424), (429, 455), (460, 473)]
lines = [l.split() for l in open(os.path.join(HERE, 'transcription.txt')) if l.strip() and not l.startswith('#')]
W = 1000; pad = 6
font = ImageFont.truetype('/System/Library/Fonts/Menlo.ttc', 22)
small = ImageFont.truetype('/System/Library/Fonts/Helvetica.ttc', 15)
tiles = []
for k in range(5):
    a = scan.crop((20, srows[k][0] - pad, 690, srows[k][1] + pad)); a = a.resize((W, int(a.height * W / a.width)), Image.LANCZOS)
    b = photo.crop((12, prows[k][0] - pad, 606, prows[k][1] + pad)); b = b.resize((W, int(b.height * W / b.width)), Image.LANCZOS)
    tiles.append((a, b, ' '.join(lines[k])))
H = sum(a.height + b.height + 40 for a, b, _ in tiles) + 30
out = Image.new('RGB', (W + 140, H), 'white'); d = ImageDraw.Draw(out)
y = 10
for k, (a, b, t) in enumerate(tiles):
    d.text((8, y + 8), f'line {k+1}\nscan', fill=(90, 90, 90), font=small); out.paste(a, (130, y)); y += a.height
    d.text((8, y + 8), 'reprint', fill=(90, 90, 90), font=small); out.paste(b, (130, y)); y += b.height
    d.text((134, y + 4), t, fill=(20, 110, 60), font=font); y += 40
out.save(os.path.join(IMG, 'verify_lines.png'))
print(out.size)
