"""Rebuild every image the report uses from the Reddit photo.

  python3 pipeline.py            (needs numpy, scipy, Pillow)

source/photo.jpeg (3120x4160, as posted)
  -> crop the tattoo, rotate 56 deg clockwise so the lines run left-right   (img/band.jpg)
  -> Richardson-Lucy deconvolution, disk PSF r=16 px, 60 iterations          (rl.py)
  -> dewarp each of the 4 curved lines along a hand-placed centreline        (dewarp.py)
  -> pad to a common 2840 px frame and MIRROR left-right (the photo is a
     mirror image: commas sit before words, and only the mirrored text reads)
  => img/m_g{k}.png  plain strip, line k = 1..4, 2840x150
     img/m16_{k}.png deconvolved strip, same frame
     img/band_mirror.jpg  the whole band mirrored (reading orientation)
"""
import os, sys, subprocess, tempfile
from PIL import Image, ImageOps

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, '..')
IMG = os.path.join(ROOT, 'img')
PY = sys.executable
OFFS = {1: 160, 2: 140, 3: 0, 4: 40}   # left offset of each dewarped line in the common frame
W = 2840

os.makedirs(IMG, exist_ok=True)
im = Image.open(os.path.join(ROOT, 'source', 'photo.jpeg'))
s = 3120 / 900
rot = im.crop([int(v * s) for v in (170, 120, 720, 850)]).rotate(-56, expand=True, resample=Image.BICUBIC)
s = rot.width / 1400
band = rot.crop((int(60 * s), int(470 * s), int(1310 * s), int(770 * s)))

with tempfile.TemporaryDirectory() as T:
    bj = os.path.join(T, 'band.jpg')
    band.save(bj, quality=92)
    band.save(os.path.join(IMG, 'band.jpg'), quality=88)
    ImageOps.mirror(band).save(os.path.join(IMG, 'band_mirror.jpg'), quality=88)
    g = ImageOps.autocontrast(Image.open(bj).convert('L'), cutoff=0.5)
    g.save(os.path.join(T, 'band_g.png'))
    subprocess.run([PY, os.path.join(HERE, 'rl.py'), bj, os.path.join(T, 'rl16.png'), '16', '60'], check=True)
    for src, pre in (('band_g.png', 'line_g'), ('rl16.png', 'L16_')):
        subprocess.run([PY, os.path.join(HERE, 'dewarp.py'), os.path.join(T, src), os.path.join(T, pre)],
                       check=True, stdout=subprocess.DEVNULL)
    for k in (1, 2, 3, 4):
        for pre, out in (('line_g', 'm_g'), ('L16_', 'm16_')):
            ln = Image.open(os.path.join(T, f'{pre}{k}.png'))
            fr = Image.new('L', (W, 150), 255)
            fr.paste(ln, (OFFS[k], 0))
            ImageOps.mirror(fr).save(os.path.join(IMG, f'{out}{k}.png'))
print('wrote', sorted(os.listdir(IMG)))
