# sbs.py x0 y0 x1 y1 scale out.png : hi-res crop above the same region of u/YefimShifrin's annotated image (yu73...), aligned
import sys
from PIL import Image, ImageOps
x0, y0, x1, y1 = map(int, sys.argv[1:5]); s = float(sys.argv[5]); out = sys.argv[6]
hi = ImageOps.autocontrast(ImageOps.grayscale(Image.open('src/threads/DSaeBhijVRs_note_3252x1829.webp')).crop((x0, y0, x1, y1)), cutoff=1).convert('RGB')
W, H = int((x1 - x0) * s), int((y1 - y0) * s)
hi = hi.resize((W, H), Image.LANCZOS)
ann = Image.open(sys.argv[7] if len(sys.argv) > 7 else 'src/reddit/fancy-looking-code-v0-yu73rq2ulh9i1.webp').convert('RGB')
k = ann.width / 1290.0
f = lambda X, Y: ((X * 0.375 + 35) * k, (Y * 0.375 + 395) * k)
a0 = f(x0, y0); a1 = f(x1, y1)
ac = ann.crop((int(a0[0]), int(a0[1]), int(a1[0]), int(a1[1]))).resize((W, H), Image.BICUBIC)
canvas = Image.new('RGB', (W, 2 * H + 6), 'white'); canvas.paste(hi, (0, 0)); canvas.paste(ac, (0, H + 6)); canvas.save(out)
