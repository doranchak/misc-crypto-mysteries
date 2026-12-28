"""Build 27-symbol (a-z + '_' space) n-gram log-prob tables from a text corpus.
Outputs <prefix>.bi (27x27 float32 log P(y|x)), <prefix>.q4 (27^4 float32 log P(d|abc), JM-interpolated 1-4 grams),
<prefix>.uni (27 float32). Usage: make_lm.py corpus.txt [more.txt ...] -o prefix"""
import sys, re, unicodedata, numpy as np
args = sys.argv[1:]; o = args.index('-o'); files = args[:o]; prefix = args[o + 1]
def norm(s):
    s = unicodedata.normalize('NFKD', s.lower())
    s = ''.join(c for c in s if not unicodedata.combining(c))
    s = s.replace('æ', 'ae').replace('œ', 'oe').replace('ß', 'ss')
    return re.sub(r'[^a-z]+', ' ', s)
txt = ' '.join(norm(open(f, encoding='utf-8', errors='ignore').read()) for f in files)
txt = '_' + '_'.join(txt.split()) + '_'
a = np.frombuffer(txt.encode(), dtype=np.uint8).astype(np.int64)
a = np.where(a == ord('_'), 26, a - 97)
print(len(a), 'symbols')
c1 = np.bincount(a, minlength=27).astype(float) + 1
c2 = np.bincount(a[:-1] * 27 + a[1:], minlength=27**2).astype(float).reshape(27, 27)
c3 = np.bincount((a[:-2] * 27 + a[1:-1]) * 27 + a[2:], minlength=27**3).astype(float).reshape(27, 27, 27)
c4 = np.bincount(((a[:-3] * 27 + a[1:-2]) * 27 + a[2:-1]) * 27 + a[3:], minlength=27**4).astype(float).reshape(27, 27, 27, 27)
# forbid '__'
p1 = c1 / c1.sum()
p2 = (c2 + 0.5 * p1[None, :]) / (c2.sum(1, keepdims=True) + 0.5)
p3 = c3 / np.maximum(c3.sum(2, keepdims=True), 1)
p4 = c4 / np.maximum(c4.sum(3, keepdims=True), 1)
q4 = 0.4 * p4 + 0.3 * p3 + 0.2 * p2[None, :, :] + 0.1 * p1[None, None, None, :]
q4 = np.maximum(q4, 1e-7)
np.log(p1).astype(np.float32).tofile(prefix + '.uni')
np.log(p2).astype(np.float32).tofile(prefix + '.bi')
np.log(q4).astype(np.float32).tofile(prefix + '.q4')
print('avg log P per symbol (q4, self):', float(np.log(q4[a[:-3], a[1:-2], a[2:-1], a[3:]]).mean()))
