"""Side-by-side figure: each glyph of the note next to the Phoenician letter it was taken from (Noto Sans Phoenician)."""
import os, json
from PIL import Image, ImageDraw, ImageFont
root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
meta = json.load(open(os.path.join(root, 'results/glyphs.json')))
first = {}
for g in meta:
    first.setdefault(g['cls'], g)
rows = [  # class, Phoenician code point offset (or None), caption
 ('A',0,'aleph → A'),('AQ',0,'aleph on its side → Ą'),('E',4,'he → E'),('I',9,'yod → I'),('K',10,'kaf → K'),
 ('M',12,'mem → M'),('N',13,'nun → N'),('P',16,'pe → P'),('R',19,'resh → R'),('D',3,'dalet → D'),
 ('Z',6,'zayin → Z'),('H',7,'ḥet → H'),('T',21,'taw → T'),('W',20,'shin → W'),('G2',18,'qof → G'),
 ('G1',2,'gimel → G?'),('O',8,'tet/ʿayin → O'),('S',17,'ṣade? → S'),('J',11,'lamed? → ?'),('C',None,'arc → C'),
]
fp = ImageFont.truetype('/System/Library/Fonts/Supplemental/NotoSansPhoenician-Regular.ttf', 96)
fs = ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial.ttf', 20)
W, H, cols = 250, 170, 5
out = Image.new('RGB', (W*cols, H*((len(rows)+cols-1)//cols)), 'white'); d = ImageDraw.Draw(out)
for i, (cls, cp, cap) in enumerate(rows):
    x, y = (i % cols)*W, (i // cols)*H
    g = Image.open(os.path.join(root, first[cls]['file']))
    g = g.resize((int(g.width*110/g.height), 110)) if g.width*110/g.height <= 125 else g.resize((125, int(g.height*125/g.width)))
    out.paste(g, (x+8, y+8))
    if cp is not None:
        d.text((x+148, y+0), chr(0x10900+cp), font=fp, fill='black')
    else:
        d.text((x+160, y+40), '—', font=fs, fill='gray')
    d.text((x+8, y+130), cap, font=fs, fill=(30,60,160))
    d.rectangle([x+2, y+2, x+W-3, y+H-3], outline=(220,220,220))
out.save(os.path.join(root, 'img/phoenician_compare.png'))
print('ok')
