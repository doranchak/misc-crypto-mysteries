# Clean end-to-end decoder for both hidden layers of the "2138" snake images.
#   python3.11 -I decode_all.py <zip png> <layer2 png> <results dir>
# Layer 1 (zip PNG):   pixels with R,G,B all >= 202, raster order (top->bottom, left->right),
#                      LSB of B,G,R per pixel, MSB-first bytes, UTF-8 text ending in NUL.
# Layer 2 (layer2 PNG): same pixel rule, boustrophedon (even rows L->R, odd rows R->L),
#                      LSB of B,G,R, MSB-first bytes; 2-byte big-endian length, then
#                      ciphertext XOR repeating key "WHITE202OX".
import sys, json, numpy as np
from PIL import Image
zpng, lpng, out = sys.argv[1:4]
KEY = b'WHITE202OX'

def stream(X, T=202, order='raster', chans=(2, 1, 0)):
    H, W, _ = X.shape
    m = X.min(2) >= T
    ys, xs = [], []
    for y in range(H):
        r = np.nonzero(m[y])[0]
        if order == 'boustro' and y % 2 == 1: r = r[::-1]
        ys.extend([y] * len(r)); xs.extend(r.tolist())
    ys = np.array(ys); xs = np.array(xs)
    bits = (X[ys, xs][:, list(chans)] & 1).reshape(-1)
    return ys, xs, bits

def tobytes(bits):
    n = len(bits) // 8 * 8
    return (bits[:n].reshape(-1, 8) * (1 << np.arange(7, -1, -1))).sum(1).astype(np.uint8).tobytes()

Z = np.array(Image.open(zpng).convert('RGB')).astype(int)
L = np.array(Image.open(lpng).convert('RGB')).astype(int)
res = {}

# ---- layer 1
ys, xs, bits = stream(Z, order='raster')
by = tobytes(bits)
end = by.index(b'\x00')
t1 = by[:end].decode('utf-8')
open(f'{out}/layer1_text.txt', 'w', encoding='utf-8').write(t1)
res['layer1'] = {'bytes': end + 1, 'bits': 8 * (end + 1), 'pixels': -(-8 * (end + 1) // 3), 'chars': len(t1),
                 'first_pixel': [int(ys[0]), int(xs[0])], 'last_pixel': [int(ys[(8 * (end + 1) - 1) // 3]), int(xs[(8 * (end + 1) - 1) // 3])]}

# ---- layer 2
ys2, xs2, bits2 = stream(L, order='boustro')
by2 = tobytes(bits2)
n = int.from_bytes(by2[:2], 'big')
ct = by2[2:2 + n]
pt = bytes(c ^ KEY[i % len(KEY)] for i, c in enumerate(ct))
t2 = pt.decode('utf-8')
open(f'{out}/layer2_plaintext.txt', 'w', encoding='utf-8').write(t2)
open(f'{out}/layer2_ciphertext.hex', 'w').write(ct.hex())
nb = 8 * (2 + n)
res['layer2'] = {'length_header': n, 'bytes': 2 + n, 'bits': nb, 'pixels': -(-nb // 3), 'chars': len(t2),
                 'first_pixel': [int(ys2[0]), int(xs2[0])], 'last_pixel': [int(ys2[(nb - 1) // 3]), int(xs2[(nb - 1) // 3])]}

# ---- sensitivity: other thresholds / orders / channel orders break layer 2
sens = []
for T in (198, 199, 200, 201, 202, 203, 204, 206):
    for order in ('boustro', 'raster'):
        for ch, nm in (((2, 1, 0), 'BGR'), ((0, 1, 2), 'RGB')):
            _, _, b = stream(L, T, order, ch)
            bb = tobytes(b[:8 * 589])
            p = bytes(c ^ KEY[i % 10] for i, c in enumerate(bb[2:589]))
            s = p.decode('utf-8', 'replace')
            sens.append({'T': T, 'order': order, 'chans': nm, 'header': int.from_bytes(bb[:2], 'big'),
                         'bad_utf8': s.count('�'), 'greek_ok': sum('Ͱ' <= c <= 'Ͽ' or 'ἀ' <= c <= '῿' for c in s)})
res['layer2_sensitivity'] = sens
json.dump(res, open(f'{out}/decode_summary.json', 'w'), indent=1, ensure_ascii=False)
print(json.dumps({k: v for k, v in res.items() if k != 'layer2_sensitivity'}, ensure_ascii=False))
for s in sens:
    if s['order'] == 'boustro' and s['chans'] == 'BGR': print(s)
print(t2)
