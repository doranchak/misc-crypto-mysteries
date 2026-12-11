"""Cut the 24 cipher lines of p.24 into strips (img/lines/p24_LL.jpg)."""
import os, sys
from PIL import Image

src, outdir = sys.argv[1], sys.argv[2]
os.makedirs(outdir, exist_ok=True)
# line centres (y in the p24 crop) from work/find_lines.py, merged bands split evenly
C = [101, 202, 303, 405, 504, 601, 701, 794, 895, 996, 1095, 1192, 1291, 1391,
     1488, 1590, 1690, 1790, 1895, 2011, 2125, 2232, 2336, 2426]
p = Image.open(src)
for i, c in enumerate(C, 1):
    p.crop((0, max(0, c - 62), p.width, min(p.height, c + 58))).save(
        os.path.join(outdir, 'p24_%02d.jpg' % i), quality=85)
print(len(C), 'lines')
