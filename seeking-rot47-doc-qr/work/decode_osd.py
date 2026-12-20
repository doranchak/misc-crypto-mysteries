# Soft-decision decoding of the hidden QR (V2-L, mask 7, 24-byte byte-mode message assumed from
# the visible pad bytes) using the image forward model as the metric.
#  - known data bits: header 0100|00011000, terminator 0000, pads EC 11 x4, ASCII MSB=0 (optional)
#  - RS(44,34) is GF(2)-linear: codeword bits = c0 + M m  (m = 168 unknown message bits)
#  - metric: SSE(d) = |y - A d|^2 over the 359 data-area modules, A from the learned-PSF model
#  - ordered-statistics decoding (OSD) + greedy/annealing refinement on m
# Usage: decode_osd.py img qrlib_dir x0 y0 sx sy [order] [ascii=1]
import sys, json, itertools
sys.path.insert(0, sys.argv[2])
import importlib.util
import numpy as np
import reedsolo
argv = sys.argv[:]
sys.argv = ['qrfit6.py', argv[1], '/dev/null', argv[2]] + argv[3:7]
spec = importlib.util.spec_from_file_location('qf6', argv[2] + '/qrfit6.py')
qf6 = importlib.util.module_from_spec(spec); spec.loader.exec_module(qf6)
from qrlib import data_positions, MASKS
from scipy.signal import fftconvolve
from scipy.optimize import lsq_linear
ORDER = int(argv[7]) if len(argv) > 7 else 2
ASCII = int(argv[8]) if len(argv) > 8 else 1
PREFIX = argv[9].encode() if len(argv) > 9 else b''
FMT = 0b110100101110110; MASK = 7; NMSG = 22
# stream: ECI 0111 + designator 00011010 (26 = UTF-8) + byte mode 0100 + count 8 bits + 8*NMSG + 0000
rng = np.random.default_rng(1)

# ---------- known data bits ----------
nd = 34 * 8
known_bit = {}
HB = 24                     # header bits before the message
hdr = '0111' + '00011010' + '0100' + format(NMSG, '08b')
for k, ch in enumerate(hdr): known_bit[k] = int(ch)
t0 = HB + 8 * NMSG
for k in range(8): known_bit[t0 + k] = 0          # terminator + zero bits to byte boundary
nb = (t0 + 8) // 8
for b in range(nb, 34):
    pad = 0xEC if (b - nb) % 2 == 0 else 0x11
    for k in range(8): known_bit[8 * b + k] = (pad >> (7 - k)) & 1
if ASCII:
    for c in range(NMSG): known_bit[HB + 8 * c] = 0
for c, ch in enumerate(PREFIX):
    for k in range(8): known_bit[HB + 8 * c + k] = (ch >> (7 - k)) & 1
unk = [k for k in range(nd) if k not in known_bit]
print('unknown message bits', len(unk))

# ---------- RS binary image ----------
rs = reedsolo.RSCodec(10)
def encode_bits(databits):
    by = bytes(int(''.join(map(str, databits[8 * i:8 * i + 8])), 2) for i in range(34))
    cw = rs.encode(by)
    return np.array([(c >> (7 - k)) & 1 for c in cw for k in range(8)], dtype=np.uint8)
base_bits = np.zeros(nd, np.uint8)
for k, v in known_bit.items(): base_bits[k] = v
c0 = encode_bits(base_bits)                       # 352 bits
Mcols = []
for k in unk:
    e = np.zeros(nd, np.uint8); e[k] = 1
    Mcols.append(encode_bits(e))                  # linear part (encode of unit vector, zero offset ok: RS linear)
M = np.stack(Mcols, 1)                            # 352 x n_unk  (over GF2)

# ---------- image model ----------
pos = data_positions(2)
maskv = np.array([int(MASKS[MASK](i, j)) for i, j in pos], np.uint8)
fixed = qf6.known.copy()
val = np.where(qf6.known, qf6.kval, 0).astype(float)
fb = [(FMT >> (14 - k)) & 1 for k in range(15)]
for k, (r, c) in enumerate(qf6.f1): val[r, c] = fb[k]; fixed[r, c] = True
for k, (r, c) in enumerate(qf6.f2): val[r, c] = fb[k]; fixed[r, c] = True
# initial soft estimate: modules with known codeword bits fixed
def bits_to_modules(cbits):
    full = np.zeros(359, np.uint8); full[:352] = cbits
    return full ^ maskv
known_cw = np.zeros(352, bool)
for k in known_bit: known_cw[k] = True
d = np.where(fixed, val, 0.5)
dm0 = bits_to_modules(c0)
for idx, (i, j) in enumerate(pos):
    if idx >= 352 or known_cw[idx]:
        d[i, j] = dm0[idx]
free_idx = [idx for idx in range(352) if not known_cw[idx]]
for it in range(4):
    K, off = qf6.fit_kernel(d)
    A_all = np.stack([-qf6.down(fftconvolve(np.outer(qf6.My[:, i], qf6.Mx[:, j]), K, mode='same')).ravel() for i, j in pos], 1)
    base = qf6.down(fftconvolve(qf6.patch - qf6.My @ np.where(fixed, val, 0) @ qf6.Mx.T, K, mode='same'))
    y = (qf6.obs - off - base).ravel()
    # fixed (known) data-area modules contribution
    dk = np.array([d[i, j] for i, j in pos])
    fx = np.array([idx not in free_idx for idx in range(359)])
    y2 = y - A_all[:, fx] @ dk[fx]
    r = lsq_linear(A_all[:, ~fx], y2, bounds=(0, 1), method='bvls', max_iter=300)
    for idx, v in zip(np.nonzero(~fx)[0], r.x):
        i, j = pos[idx]; d[i, j] = v
    print('soft iter', it, 'rms %.4f' % np.sqrt(np.mean((A_all[:, ~fx] @ r.x - y2) ** 2)), flush=True)
soft_mod = np.array([d[i, j] for i, j in pos])
G = A_all.T @ A_all; bvec = A_all.T @ y; yy = y @ y
def sse(dm):
    dm = dm.astype(float)
    return yy - 2 * bvec @ dm + dm @ G @ dm

# soft codeword-bit estimates and reliabilities
soft_cbit = np.where(maskv[:352] == 1, 1 - soft_mod[:352], soft_mod[:352])

def codeword_from_m(m):
    return (c0 ^ ((M.astype(np.int64) @ m.astype(np.int64)) % 2).astype(np.uint8))

# ---------- OSD ----------
U_pos = [k for k in range(352) if not known_cw[k]]     # unknown codeword positions (msg + parity)
rel = np.abs(soft_cbit[U_pos] - 0.5)
order = np.argsort(-rel)
# rows of M restricted to unknown positions: bit_k = c0_k + M_k m
Mu = M[U_pos].astype(np.uint8)
c0u = c0[U_pos]
# Gaussian elimination to find info set of most reliable positions
nm = M.shape[1]
basis_rows = []; R = []
pivots = {}
Mred = []
info = []
work = []
# incremental GF2 basis
B = np.zeros((0, nm), np.uint8)
piv_cols = []
for p in order:
    row = Mu[p].copy()
    for (bi, pc) in enumerate(piv_cols):
        if row[pc]:
            row ^= B[bi]
    nz = np.nonzero(row)[0]
    if len(nz) == 0:
        continue
    pc = nz[0]
    # reduce existing basis
    for bi in range(len(B)):
        if B[bi][pc]:
            B[bi] ^= row
    B = np.vstack([B, row]); piv_cols.append(pc); info.append(p)
    if len(info) == nm:
        break
print('info set size', len(info), 'min reliability in set %.3f' % rel[info[-1]])
# Solve m from hard decisions on info positions: Mu[info] m = hard - c0u (GF2)
Mi = Mu[info].astype(np.uint8)
def gf2_solve(Amat, bvec_):
    A_ = np.concatenate([Amat.copy(), bvec_.reshape(-1, 1)], 1).astype(np.uint8)
    n, mcols = Amat.shape
    r_ = 0; pivc = []
    for c in range(mcols):
        piv = None
        for rr in range(r_, n):
            if A_[rr, c]:
                piv = rr; break
        if piv is None: continue
        A_[[r_, piv]] = A_[[piv, r_]]
        for rr in range(n):
            if rr != r_ and A_[rr, c]:
                A_[rr] ^= A_[r_]
        pivc.append(c); r_ += 1
    x = np.zeros(mcols, np.uint8)
    for rr, c in enumerate(pivc):
        x[c] = A_[rr, -1]
    return x
# precompute inverse of Mi via solving for identity columns (so m = Minv @ rhs)
Minv = np.stack([gf2_solve(Mi, np.eye(nm, dtype=np.uint8)[:, k]) for k in range(nm)], 1)
hard_info = (soft_cbit[np.array(U_pos)[info]] > 0.5).astype(np.uint8)
rhs0 = hard_info ^ c0u[info]
def eval_rhs(rhs):
    m = (Minv.astype(np.int64) @ rhs.astype(np.int64)) % 2
    cw = codeword_from_m(m)
    return sse(bits_to_modules(cw)), m, cw
best = eval_rhs(rhs0)
print('OSD-0 sse %.2f' % best[0], flush=True)
least = np.argsort(rel[info])     # least reliable within info set first
L1 = least[:min(nm, 168)]
cands = []
for k in L1:
    r_ = rhs0.copy(); r_[k] ^= 1
    s, m, cw = eval_rhs(r_)
    cands.append((s, (k,)))
    if s < best[0]: best = (s, m, cw)
print('OSD-1 best sse %.2f' % best[0], flush=True)
if ORDER >= 2:
    L2 = least[:60]
    for a_, b_ in itertools.combinations(L2, 2):
        r_ = rhs0.copy(); r_[a_] ^= 1; r_[b_] ^= 1
        s, m, cw = eval_rhs(r_)
        if s < best[0]: best = (s, m, cw)
    print('OSD-2 best sse %.2f' % best[0], flush=True)

# ---------- greedy refinement over m ----------
def refine(m, iters=3):
    s, _, _ = eval_m(m)
    for _ in range(iters):
        improved = False
        for k in rng.permutation(nm):
            m2 = m.copy(); m2[k] ^= 1
            s2 = eval_m(m2)[0]
            if s2 < s:
                m, s, improved = m2, s2, True
        if not improved: break
    return s, m
def eval_m(m):
    cw = codeword_from_m(m)
    return sse(bits_to_modules(cw)), m, cw
s, m = refine(best[1])
print('greedy-refined sse %.2f' % s)
cw = codeword_from_m(m)
data = bytes(int(''.join(map(str, cw[8 * i:8 * i + 8])), 2) for i in range(44))
msg = data[1:26]
bits = ''.join(format(b, '08b') for b in data[:34])
text = bytes(int(bits[HB + 8 * k:HB + 8 + 8 * k], 2) for k in range(NMSG))
print('candidate message bytes:', text.hex())
print('printable fraction', sum(32 <= c < 127 for c in text) / NMSG)
# baseline: sse of pure soft-hard reading
json.dump({'sse': float(s), 'msg_hex': text.hex(), 'm': m.tolist(), 'prefix': PREFIX.decode()}, open('results/osd_result.json', 'w'))
hard_mod = (soft_mod > 0.5).astype(np.uint8)
cand_mod = bits_to_modules(cw)
print('module disagreements with soft-hard reading: %d of 352' % int((hard_mod[:352] != cand_mod[:352]).sum()))
