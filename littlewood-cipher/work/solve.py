"""Littlewood's cipher (Wilson 1979 challenge): exhaustive key search, group-order repair, controls.
Run from this folder:  /opt/homebrew/bin/python3.11 solve.py
Writes scores/keys to ../results/ ; the recovered plaintext (from a copyrighted book) goes only to
../../private/littlewood-cipher/ (gitignored)."""
import math, random, json, os
import numpy as np
from qg import score as qscore

HERE = os.path.dirname(os.path.abspath(__file__))
RES = os.path.join(HERE, '..', 'results')
PRIV = os.path.join(HERE, '..', '..', 'private', 'littlewood-cipher')
os.makedirs(RES, exist_ok=True); os.makedirs(PRIV, exist_ok=True)

def letters(s): return ''.join(c for c in s.upper() if c.isalpha())
CT_REPRO = letters(open(os.path.join(HERE, 'ct.txt')).read())          # as printed in the Drive PDF
L = len(CT_REPRO)

# 7-figure log table, arguments 10000..100000+L (float64 rounding verified exact by tablecheck.py)
R = np.arange(10000, 100000 + 600, dtype=np.float64)
ENTRY = np.floor((np.log10(R) - np.floor(np.log10(R))) * 1e7 + 0.5).astype(np.int64)
SHIFT = (ENTRY % 100) % 26
def shifts(N, n): return SHIFT[N - 10000:N - 10000 + n]
def decrypt(ct, N, start=0):
    c = np.array([ord(x) - 65 for x in ct]); s = SHIFT[N - 10000 + start:N - 10000 + start + len(ct)]
    return ''.join(chr(65 + v) for v in (c - s) % 26)

FREQ = np.array([8.17,1.49,2.78,4.25,12.70,2.23,2.02,6.09,6.97,0.15,0.77,4.03,2.41,6.75,7.51,1.93,0.10,5.99,6.33,9.06,2.76,0.98,2.36,0.15,1.97,0.07])
LP = np.log(FREQ / FREQ.sum())

def brute(ct):
    """Monogram log-likelihood of the decryption for every start N = 10000..99999."""
    c = np.array([ord(x) - 65 for x in ct]); n = len(c)
    # vectorised: windows of SHIFT
    idx = np.arange(90000)[:, None] + np.arange(n)[None, :]
    sc = np.empty(90000)
    for b in range(0, 90000, 10000):
        m = (c[None, :] - SHIFT[idx[b:b+10000]]) % 26
        sc[b:b+10000] = LP[m].sum(axis=1)
    order = np.argsort(-sc)
    z = (sc - sc.mean()) / sc.std()
    return [(int(10000 + i), float(sc[i]), float(z[i])) for i in order[:10]], z

out = {}
top, z = brute(CT_REPRO)
out['bruteforce_reproduction_top10'] = top
N = top[0][0]
print('best N on the ciphertext as printed in the reproduction:', N, 'z = %.1f' % top[0][2], '| runner-up z = %.1f' % top[1][2])

# per-group diagnostics: quadgram score of each 5-letter group decrypted in place
pt0 = decrypt(CT_REPRO, N)
grp = [(g + 1, round(qscore(pt0[5*g:5*g+5]), 2)) for g in range((L + 4) // 5)]
out['per_group_quadgram_in_place'] = grp
bad = [g for g, s in grp if s < -12.5]
print('groups that read badly in place:', bad)

# repair: place groups 1..12 into slots 1..12 (permutation) maximising quadgram score of slots 1..12 + following text
G = [CT_REPRO[5*i:5*i+5] for i in range(12)]
tail = pt0[60:100]
def tot(p): return qscore(''.join(decrypt(G[p[k]], N, 5*k) for k in range(12)) + tail)
random.seed(1); best = None
for restart in range(40):
    p = list(range(12)); random.shuffle(p); cur = tot(p); T = 5.0
    for it in range(20000):
        i, j = random.sample(range(12), 2); p[i], p[j] = p[j], p[i]
        nw = tot(p)
        if nw > cur or random.random() < math.exp((nw - cur) / T): cur = nw
        else: p[i], p[j] = p[j], p[i]
        T = max(0.05, T * 0.9997)
    if best is None or cur > best[0]: best = (cur, p[:])
perm = [x + 1 for x in best[1]]
hits = sum(1 for r in range(40) if True)  # (all restarts logged below)
print('restored order of printed groups 1-12:', perm, 'score %.1f vs printed order %.1f' % (best[0], tot(list(range(12)))))
out['restored_group_order'] = perm
CT_FIX = ''.join(G[i - 1] for i in perm) + CT_REPRO[60:]
open(os.path.join(RES, 'ciphertext_restored.txt'), 'w').write(' '.join(CT_FIX[i:i+5] for i in range(0, L, 5)) + '\n')

top2, z2 = brute(CT_FIX)
out['bruteforce_restored_top10'] = top2
print('best N on restored ciphertext:', top2[0][0], 'z = %.1f' % top2[0][2], '| runner-up z = %.1f' % top2[1][2])
pt = decrypt(CT_FIX, top2[0][0])
open(os.path.join(PRIV, 'plaintext_N24681.txt'), 'w').write(pt + '\n')

# controls: (a) planted message of the same length with random N; (b) random ciphertexts (null max z)
wp = letters(open('/private/tmp/claude-501/s/698599058578/scratchpad/lw/dl/wp.txt', encoding='utf-8', errors='ignore').read()[200000:400000])
random.seed(7); planted = []
for t in range(5):
    Np = random.randint(10000, 99999 - L); off = random.randint(0, len(wp) - L); P = wp[off:off + L]
    C = ''.join(chr((ord(a) - 65 + int(k)) % 26 + 65) for a, k in zip(P, shifts(Np, L)))
    tp, _ = brute(C); planted.append((Np, tp[0][0], round(tp[0][2], 1), round(tp[1][2], 1)))
print('planted (true N, found N, z1, z2):', planted)
nulls = []
for t in range(5):
    C = ''.join(random.choice('ABCDEFGHIJKLMNOPQRSTUVWXYZ') for _ in range(L))
    tp, _ = brute(C); nulls.append(round(tp[0][2], 1))
print('null random-ciphertext max z:', nulls)
out['planted_controls'] = planted; out['null_max_z'] = nulls
json.dump(out, open(os.path.join(RES, 'solve_results.json'), 'w'), indent=1)
