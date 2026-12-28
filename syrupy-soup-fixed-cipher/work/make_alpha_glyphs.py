"""Make transparent-background versions of the glyph crops for the encoder (img/glyphs_alpha/*.png)."""
import os, glob
import numpy as np
from PIL import Image
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
out = os.path.join(ROOT, 'img', 'glyphs_alpha'); os.makedirs(out, exist_ok=True)
for f in sorted(glob.glob(os.path.join(ROOT, 'img', 'glyphs', '*.jpg'))):
    g = np.asarray(Image.open(f).convert('L')).astype(float)
    bg = np.percentile(g, 80); ink = np.percentile(g, 2)
    a = np.clip((bg - 18 - g) / max(bg - 18 - ink, 1), 0, 1) ** 0.8
    rgba = np.zeros(g.shape + (4,), np.uint8); rgba[..., 3] = (a * 255).astype(np.uint8)
    rgba[..., :3] = 20
    Image.fromarray(rgba, 'RGBA').save(os.path.join(out, os.path.basename(f)[:-4] + '.png'))
print(len(os.listdir(out)), 'alpha glyphs')
