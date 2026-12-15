"""zoom.py IDX [scale]: write a 2x upscaled copy of one unsolved notice image for close reading."""
import json, sys
from PIL import Image
N = json.load(open('data/notices.json')); U = [n for n in N if n['unsolved']]
k = int(sys.argv[1]); sc = float(sys.argv[2]) if len(sys.argv) > 2 else 1.5
im = Image.open('img/' + U[k]['img'].replace('/', '_')).convert('L')
w, h = im.size
if w * sc > 1900: sc = 1900 / w
im = im.resize((int(w*sc), int(h*sc)), Image.LANCZOS)
out = f"/private/tmp/claude-501/s/530586754646/scratchpad/zoom_{k}.png"; im.save(out); print(out, im.size)
