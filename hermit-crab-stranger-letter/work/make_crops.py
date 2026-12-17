"""Zoomed crops of the cells discussed in the report (written to results/crops/)."""
import os
from PIL import Image, ImageEnhance
from common import SRC, RES

grid = Image.open(os.path.join(SRC, "kh6nw8x4xald1.jpg"))
out = os.path.join(RES, "crops")
os.makedirs(out, exist_ok=True)

CROPS = {
    # name: (image, box, scale)
    "row18_cols1-5.png": (grid, (40, 742, 262, 806), 3),      # 19 10 9 15 1 : the "15" OP read as S
    "r6c11_overwritten.png": (grid, (352, 345, 478, 395), 4),  # 17 [25/23] 16
    "r4c5_blank.png": (grid, (120, 290, 262, 334), 3),         # 13 [ ] 23
    "r8c13_blank.png": (grid, (452, 410, 560, 452), 3),        # 18 [ ] 14
    "r1c1_dot.png": (grid, (55, 205, 160, 250), 3),            # "16." 4 23
}
for name, (im, box, s) in CROPS.items():
    c = im.crop(box)
    if s != 1:
        c = c.resize((c.width * s, c.height * s), Image.LANCZOS)
        c = ImageEnhance.Contrast(c).enhance(1.3)
    c.save(os.path.join(out, name))
    print(name, c.size)
