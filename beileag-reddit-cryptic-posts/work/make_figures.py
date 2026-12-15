"""Make img/thumb_panel.png (README thumbnail source) and img/qr_strip.png.
Run: /opt/homebrew/bin/python3.11 make_figures.py"""
import os
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); IMG = os.path.join(HERE, '../img')
F = '/System/Library/Fonts/Supplemental/'
def font(name, size): return ImageFont.truetype(F + name, size)
W, H = 1500, 1000
im = Image.new('RGB', (W, H), 'white'); d = ImageDraw.Draw(im)
photo = Image.open(os.path.join(IMG, 'forest_or_trees_4nb91iikzv441.jpg')).convert('RGB')
pw = 760; ph = round(photo.height * pw / photo.width); photo = photo.resize((pw, ph), Image.LANCZOS)
im.paste(photo, (20, 70))
d.text((20, 15), 'u/Beileag  “Forest or trees?”  (Reddit, Dec 2019)', font=font('Arial Bold.ttf', 34), fill='black')
d.text((20, 70 + ph + 8), 'JPEG + appended 7z archive  →  Vici.rtf', font=font('Arial Bold.ttf', 30), fill='#b00000')
# QR row
x = 20; y = 70 + ph + 60
for title, f in (('The Mother', 'the_mother_ghscvqgrxi441.png'), ('The Father', 'the_father_8kgnv740yi441.png'), ('Origin', 'origin_82l3yhaxdt441.png')):
    q = Image.open(os.path.join(IMG, f)).convert('RGB').resize((200, 200), Image.LANCZOS)
    im.paste(q, (x, y)); d.text((x + 10, y + 200), title, font=font('Arial Bold.ttf', 24), fill='black'); x += 260
# right column: hidden text
rx = 810
d.rectangle((rx - 10, 70, W - 20, 600), outline='#b00000', width=4)
d.text((rx + 5, 80), 'Hidden Vici.rtf:', font=font('Arial Bold.ttf', 30), fill='#b00000')
lines = ['The theory. The lie.', 'Some know. A few steer.', 'Most are ignorant.', 'Men united in thought.', 'Diversed in origin.',
         'They steer us. They shepard us.', 'Some believe they exist.', 'Some believe their malice.', 'Only some are right.']
yy = 130
for ln in lines:
    d.text((rx + 5, yy), ln, font=font('Georgia.ttf', 33), fill='black'); yy += 50
d.text((rx, 625), 'Other layers:', font=font('Arial Bold.ttf', 28), fill='black')
other = ['Genesis: HTML hex entities', 'Salvation / Labour: Caesar', 'Unveiled: autokey, primer SIXTYFOUR', 'QR codes: dead qrco.de links',
         '4 transposed posts: unsolved']
yy = 665
for ln in other:
    d.text((rx, yy), '• ' + ln, font=font('Arial.ttf', 28), fill='#222'); yy += 42
im.save(os.path.join(IMG, 'thumb_panel.png'))
print('thumb_panel.png', im.size)
