"""montage2.py OUTPREFIX IDS... : montage of notices by global unsolved index (see data/unsolved_index.tsv), width-normalised."""
import json, sys
from PIL import Image, ImageDraw
N = json.load(open('data/notices.json'))
U = [n for n in N if n['unsolved']]
pref = sys.argv[1]; ids = []
for a in sys.argv[2:]:
    if '-' in a: x, y = map(int, a.split('-')); ids += list(range(x, y+1))
    else: ids.append(int(a))
import re
mw = re.search(r'_w(\d+)', pref); TW = int(mw.group(1)) if mw else 760
ims = []
for k in ids:
    n = U[k]; im = Image.open('img/' + n['img'].replace('/', '_')).convert('L')
    sc = min(1.0, TW / im.size[0]); im = im.resize((int(im.size[0]*sc), max(1, int(im.size[1]*sc))))
    ims.append((k, n, im))
W = TW + 120; H = sum(i.size[1] + 8 for _, _, i in ims)
M = Image.new('L', (W, H), 255); d = ImageDraw.Draw(M); y = 0
for k, n, i in ims:
    d.text((2, y + 2), f"#{k}", fill=0); d.text((2, y + 14), n['date'], fill=0); d.text((2, y + 26), n['sig'][:14], fill=0)
    M.paste(i, (120, y)); y += i.size[1] + 8; d.line((0, y - 4, W, y - 4), fill=100)
out = f"/private/tmp/claude-501/s/530586754646/scratchpad/{pref}.png"; M.save(out); print(out, M.size)
