# Verify the decoded QR content against the image:
#  1. build the full 25x25 matrix for the decoded text (ECI 26 + byte mode, V2-L, mask 7)
#  2. check it equals segno's encoding and that zxing reads a clean rendering
#  3. fit the learned-PSF model with ALL modules known -> rms
#  4. null control: same structure, random 6-char suffixes / random URLs -> rms distribution
# Usage: verify_decode.py img qrlib_dir x0 y0 sx sy text
import sys, json, string
sys.path.insert(0, sys.argv[2])
import importlib.util
import numpy as np, segno, zxingcpp, reedsolo
argv = sys.argv[:]
sys.argv = ['qrfit6.py', argv[1], '/dev/null', argv[2]] + argv[3:7]
spec = importlib.util.spec_from_file_location('qf6', argv[2] + '/qrfit6.py')
qf6 = importlib.util.module_from_spec(spec); spec.loader.exec_module(qf6)
from qrlib import function_map, data_positions, MASKS, bch_format, ECBITS
from scipy.signal import fftconvolve
TEXT = argv[7]
rs = reedsolo.RSCodec(10)
pos = data_positions(2)
known, kval, f1, f2 = function_map(2)


def build(text, ecl='L', mask=7):
    b = text.encode('utf-8')
    bits = '0111' + '00011010' + '0100' + format(len(b), '08b') + ''.join(format(c, '08b') for c in b)
    cap = 34 * 8
    bits += '0' * min(4, cap - len(bits))
    bits += '0' * (-len(bits) % 8)
    data = [int(bits[i:i + 8], 2) for i in range(0, len(bits), 8)]
    k = 0
    while len(data) < 34:
        data.append(0xEC if k % 2 == 0 else 0x11); k += 1
    cw = rs.encode(bytes(data))
    cbits = [(c >> (7 - i)) & 1 for c in cw for i in range(8)] + [0] * 7
    g = np.where(known, kval, 0).astype(int)
    fmt = bch_format((ECBITS[ecl] << 3) | mask)
    fb = [(fmt >> (14 - k)) & 1 for k in range(15)]
    for k, (r, c) in enumerate(f1): g[r, c] = fb[k]
    for k, (r, c) in enumerate(f2): g[r, c] = fb[k]
    for (i, j), v in zip(pos, cbits):
        g[i, j] = v ^ int(MASKS[mask](i, j))
    return g


g = build(TEXT)
q = segno.make_qr(TEXT, version=2, error='l', mask=7, eci=True, boost_error=False)
gs = np.array([[int(b) for b in row] for row in q.matrix])
print('segno (eci=True, V2-L, mask 7) identical to decoded matrix:', bool((gs == g).all()), 'diff modules', int((gs != g).sum()))
clean = np.kron(np.pad(1 - g, 4, constant_values=1), np.ones((10, 10))).astype(np.uint8) * 255
r = zxingcpp.read_barcodes(clean)
print('zxing reads clean render:', [(x.text, str(x.format), x.ec_level if hasattr(x, 'ec_level') else '') for x in r])
np.save('results/decoded_matrix.npy', g)


def fit_full(gm, iters=3):
    d = gm.astype(float)
    K, off = qf6.fit_kernel(d)
    pred = off + qf6.down(fftconvolve(qf6.hires(d), K, mode='same'))
    return np.sqrt(np.mean((qf6.obs - pred) ** 2)), K, off, pred


rms_dec, K, off, pred = fit_full(g)
print('decoded matrix, all modules known: rms %.4f' % rms_dec)
np.save('results/decoded_pred.npy', pred)
json.dump({'K': K.tolist(), 'off': off, 'rms': rms_dec}, open('results/decoded_model.json', 'w'))
rng = np.random.default_rng(7)
alph = string.ascii_letters + string.digits
null1 = []
for t in range(300):
    s = 'https://qrco.de/b' + ''.join(rng.choice(list(alph), 5))
    null1.append(fit_full(build(s))[0])
null1 = np.array(null1)
print('null A (https://qrco.de/b + 5 random chars, n=300): rms min %.4f mean %.4f sd %.4f' % (null1.min(), null1.mean(), null1.std()))
print('decoded z-score vs null A: %.1f' % ((null1.mean() - rms_dec) / null1.std()))
# single-character variants of the suffix
var = []
for p in range(16, len(TEXT)):
    for ch in alph:
        if ch == TEXT[p]: continue
        s = TEXT[:p] + ch + TEXT[p + 1:]
        var.append((fit_full(build(s))[0], s))
var.sort()
print('best single-char variant rms %.4f (decoded %.4f); variants better than decoded: %d of %d' % (var[0][0], rms_dec, sum(v < rms_dec for v, _ in var), len(var)))
# other masks / EC levels for the same text
for e in 'LMQH':
    for m in range(8):
        pass
json.dump({'rms_decoded': rms_dec, 'null_A': null1.tolist(), 'best_variant_rms': var[0][0], 'n_variants': len(var)}, open('results/verify.json', 'w'))
