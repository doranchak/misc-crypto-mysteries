import sys
from PIL import Image, ImageDraw
out, cols, cw = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
files = sys.argv[4:]
ims = []
for f in files:
    im = Image.open(f).convert('RGB')
    s = cw / im.width
    im = im.resize((cw, max(1, int(im.height * s))))
    ims.append((f.split('/')[-1], im))
rows = [ims[i:i+cols] for i in range(0, len(ims), cols)]
H = sum(max(im.height for _, im in r) + 18 for r in rows)
sheet = Image.new('RGB', (cols * cw, H), 'white')
d = ImageDraw.Draw(sheet)
y = 0
for r in rows:
    h = max(im.height for _, im in r)
    for i, (n, im) in enumerate(r):
        d.text((i * cw + 4, y + 2), n, fill='red')
        sheet.paste(im, (i * cw, y + 16))
    y += h + 18
sheet.save(out)
print(sheet.size)
