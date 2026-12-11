#!/usr/bin/env python3
"""Enlarge part of a 300-dpi page render for reading, with the yellow
highlighter removed (min(R,G), then a 60..200 contrast stretch).

usage: zoom.py PAGE_PNG x0 y0 x1 y1 scale OUT_PNG
       (coordinates in 300-dpi page pixels, e.g. from results/boxes.json;
        PAGE_PNG is a page rendered by extract.py, e.g. _render/hi/p-12.png)
"""
import sys
import numpy as np
from PIL import Image

src, x0, y0, x1, y1, s, out = sys.argv[1], *map(int, sys.argv[2:6]), float(sys.argv[6]), sys.argv[7]
a = np.asarray(Image.open(src).convert("RGB").crop((x0, y0, x1, y1))).astype(float)
g = np.clip((np.minimum(a[..., 0], a[..., 1]) - 60) / (200 - 60) * 255, 0, 255).astype(np.uint8)
o = Image.fromarray(g)
o.resize((int(o.width * s), int(o.height * s)), Image.LANCZOS).save(out)
