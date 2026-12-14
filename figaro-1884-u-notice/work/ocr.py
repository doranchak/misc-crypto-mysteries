"""OCR the Figaro notice clippings with tesseract (3x upscale, Otsu threshold).
usage: python3.11 -I ocr.py <img_dir> <out_tsv>"""
import sys, os, subprocess, glob, tempfile
from PIL import Image, ImageOps
import numpy as np
src, out = sys.argv[1], sys.argv[2]
WL = "0123456789abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ.-"
rows = []
tmp = tempfile.mkdtemp()
for f in sorted(glob.glob(os.path.join(src, '*.jpg'))):
    im = Image.open(f).convert('L')
    im = im.resize((im.width*3, im.height*3), Image.LANCZOS)
    a = np.asarray(im).astype(float)
    # Otsu
    hist, _ = np.histogram(a, 256, (0, 256)); p = hist/hist.sum(); best=(0,128)
    for t in range(1,255):
        w0=p[:t].sum(); w1=1-w0
        if w0==0 or w1==0: continue
        m0=(np.arange(t)*p[:t]).sum()/w0; m1=(np.arange(t,256)*p[t:]).sum()/w1
        v=w0*w1*(m0-m1)**2
        if v>best[0]: best=(v,t)
    b = Image.fromarray(((a > best[1])*255).astype(np.uint8))
    pth = os.path.join(tmp, 'x.png'); b.save(pth)
    r = subprocess.run(['tesseract', pth, '-', '--psm', '6', '-c', 'tessedit_char_whitelist='+WL+' '],
                       capture_output=True, text=True)
    txt = ' / '.join(l.strip() for l in r.stdout.splitlines() if l.strip())
    rows.append((os.path.basename(f), txt))
with open(out, 'w') as fh:
    for n, t in rows: fh.write(f"{n}\t{t}\n")
print(len(rows))
