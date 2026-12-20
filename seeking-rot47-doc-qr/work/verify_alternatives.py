# rms of the full binary model for the decoded text under alternative encodings
# (no ECI header as segno would write it, other masks, other EC levels) -> the image prefers ECI 26 + L + mask 7
import sys
sys.path.insert(0, sys.argv[2])
import importlib.util
import numpy as np, segno
argv = sys.argv[:]
sys.argv = ['verify_decode.py'] + argv[1:]
spec = importlib.util.spec_from_file_location('vd', argv[2] + '/verify_decode.py')
src = open(argv[2] + '/verify_decode.py').read().split("g = build(TEXT)")[0]
ns = {'__name__': 'vd'}
exec(compile(src, 'verify_decode_head', 'exec'), ns)
build, qf6 = ns['build'], ns['qf6']
from scipy.signal import fftconvolve
def rms_of(gm):
    d = gm.astype(float); K, off = qf6.fit_kernel(d)
    pred = off + qf6.down(fftconvolve(qf6.hires(d), K, mode='same'))
    return np.sqrt(np.mean((qf6.obs - pred) ** 2))
T = argv[7]
print('ECI 26 + byte, L, mask 7 (decoded): %.4f' % rms_of(build(T)))
for m in range(7):
    print('ECI 26 + byte, L, mask %d          : %.4f' % (m, rms_of(build(T, 'L', m))))
for e in 'M':
    q = segno.make_qr(T, version=2, error=e.lower(), mask=7, boost_error=False)
    print('no ECI (segno), %s, mask 7          : %.4f' % (e, rms_of(np.array([[int(b) for b in r] for r in q.matrix]))))
q = segno.make_qr(T, version=2, error='l', mask=7, boost_error=False)
print('no ECI (segno), L, mask 7          : %.4f' % rms_of(np.array([[int(b) for b in r] for r in q.matrix])))
for s in ['https://example.com/abcd', 'https://bit.ly/3abcdEF12', 'https://tinyurl.com/y2ab']:
    q = segno.make_qr(s, version=2, error='l', mask=7, boost_error=False)
    print('unrelated %-26s: %.4f' % (s, rms_of(np.array([[int(b) for b in r] for r in q.matrix]))))
