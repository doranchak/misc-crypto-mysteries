"""montage.py SIG [start] [count] [scale] -> scratch montage of unsolved notices with a given heading (sig), labelled by index/date."""
import json, sys
from PIL import Image, ImageDraw
N = json.load(open('data/notices.json'))
sig = sys.argv[1]; st = int(sys.argv[2]) if len(sys.argv) > 2 else 0
cnt = int(sys.argv[3]) if len(sys.argv) > 3 else 20; sc = float(sys.argv[4]) if len(sys.argv) > 4 else 0.5
allu = len(sys.argv) > 5 and sys.argv[5] == 'all'
U = [n for n in N if (n['unsolved'] or allu) and (n['sig'] == sig or sig == '*')]
sel = U[st:st+cnt]
ims = []
for k, n in enumerate(sel):
    im = Image.open('img/' + n['img'].replace('/', '_')).convert('L') if not allu else Image.open(dl(n)).convert('L')
    im = im.resize((max(1, int(im.size[0]*sc)), max(1, int(im.size[1]*sc))))
    ims.append((st+k, n, im))
W = max(i.size[0] for _, _, i in ims) + 150; H = sum(i.size[1] + 6 for _, _, i in ims)
M = Image.new('L', (W, H), 255); d = ImageDraw.Draw(M); y = 0
for k, n, i in ims:
    d.text((2, y + 2), f"{k} {n['date']}", fill=0); M.paste(i, (150, y)); y += i.size[1] + 6
    d.line((0, y - 3, W, y - 3), fill=128)
out = f"/private/tmp/claude-501/s/530586754646/scratchpad/m_{sig or 'none'}_{st}.png"
M.save(out); print(out, M.size, len(U))
