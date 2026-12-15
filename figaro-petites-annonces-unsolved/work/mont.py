"""mont.py OUT IDX... : stack unsolved-notice images (width 1100) into one PNG in the scratchpad."""
import json, sys
from PIL import Image
N = json.load(open('data/notices.json')); U = [n for n in N if n['unsolved']]
out = sys.argv[1]; ids = [int(x) for x in sys.argv[2:]]; ims = []
for k in ids:
    im = Image.open('img/' + U[k]['img'].replace('/', '_')).convert('L')
    sc = 1100 / im.size[0]; ims.append(im.resize((1100, int(im.size[1] * sc))))
H = sum(i.size[1] + 10 for i in ims); o = Image.new('L', (1100, H), 255); y = 0
for i in ims: o.paste(i, (0, y)); y += i.size[1] + 10
p = '/private/tmp/claude-501/s/530586754646/scratchpad/' + out + '.png'; o.save(p); print(p, o.size)
