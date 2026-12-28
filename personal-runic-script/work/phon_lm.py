"""Phoneme 4-gram LM (Jelinek-Mercer interpolated 1..4-grams, no word spaces) from lyric lines via CMUdict.
usage: python3.11 -I phon_lm.py CMUDICT LYRICS_LINES OUTDIR VARIANT
VARIANT: splitIU / splitIHUH = split with the off-glides written as IY/UW resp. IH/UH
         atomic  = 39 ARPAbet phonemes, diphthongs as single symbols
         split   = AY->AA+I' EY->EH+I' OY->AO+I' AW->AA+U' OW->AO+U' (dedicated off-glide symbols I' U')
         splitER = split + ER -> AH+R
         stress  = atomic but AH0 (schwa) kept apart from AH1/2 (strut) and ER0 apart from ER1
Writes OUTDIR/<variant>.lp4 (float32 log10 P(d|abc), A^4), .lp3, .lp2, .lp1 and <variant>.alph (one phoneme name per line)."""
import sys, re, os, math
import numpy as np
cmudict, lyr, outdir, var = sys.argv[1:5]
def conv(ph):
    out = []
    for x in ph:
        base = re.sub(r'\d', '', x)
        if var == 'stress':
            if base in ('AH', 'ER') and x.endswith('0'): out.append(base + '0'); continue
            out.append(base); continue
        if var in ('split', 'splitER', 'splitIU', 'splitIHUH'):
            gi, gu = {'splitIU': ('IY', 'UW'), 'splitIHUH': ('IH', 'UH')}.get(var, ("I'", "U'"))
            sp = {'AY': ['AA', gi], 'EY': ['EH', gi], 'OY': ['AO', gi], 'AW': ['AA', gu], 'OW': ['AO', gu]}
            if base in sp: out += sp[base]; continue
            if var == 'splitER' and base == 'ER': out += ['AH', 'R']; continue
        out.append(base)
    return out
cmu = {}
for line in open(cmudict, encoding='latin-1'):
    p = line.split('#')[0].split()
    if not p or '(' in p[0]: continue
    cmu[p[0]] = conv(p[1:])
names = sorted({x for v in cmu.values() for x in v})
ix = {n: i for i, n in enumerate(names)}; A = len(names)
seqs = []; cur = []
for line in open(lyr):
    ws = line.split()
    if all(w in cmu for w in ws):
        for w in ws: cur += [ix[x] for x in cmu[w]]
    else:
        if len(cur) > 8: seqs.append(np.array(cur, dtype=np.int64))
        cur = []
if cur: seqs.append(np.array(cur, dtype=np.int64))
c = [None] + [np.zeros(A ** n, dtype=np.float64) for n in range(1, 5)]
for v in seqs:
    for n in range(1, 5):
        if len(v) < n: continue
        idx = np.zeros(len(v) - n + 1, dtype=np.int64)
        for k in range(n): idx = idx * A + v[k:len(v) - n + 1 + k]
        c[n] += np.bincount(idx, minlength=A ** n)
N = c[1].sum()
p1 = (c[1] + 0.5) / (N + 0.5 * A)
def cond(n):  # ML P(last | first n-1), shape A^n
    ctx = c[n].reshape(-1, A).sum(1)
    with np.errstate(invalid='ignore', divide='ignore'):
        r = c[n].reshape(-1, A) / ctx[:, None]
    return np.nan_to_num(r).reshape(-1)
lam = {2: (0.75, 0.25), 3: (0.6, 0.28, 0.12), 4: (0.45, 0.3, 0.17, 0.08)}
P2 = lam[2][0] * cond(2) + lam[2][1] * np.tile(p1, A)
P3 = lam[3][0] * cond(3) + lam[3][1] * np.tile(cond(2), A) + lam[3][2] * np.tile(p1, A * A)
P4 = lam[4][0] * cond(4) + lam[4][1] * np.tile(cond(3), A) + lam[4][2] * np.tile(cond(2), A * A) + lam[4][3] * np.tile(p1, A ** 3)
os.makedirs(outdir, exist_ok=True)
for name, arr in (('lp1', p1), ('lp2', P2), ('lp3', P3), ('lp4', P4)):
    np.log10(np.maximum(arr, 1e-9)).astype(np.float32).tofile(f'{outdir}/{var}.{name}')
open(f'{outdir}/{var}.alph', 'w').write('\n'.join(names) + '\n')
freq = sorted(zip(c[1] / N, names), reverse=True)
print(var, 'A', A, 'phonemes', int(N), 'top:', ' '.join(f'{n}:{f*100:.1f}' for f, n in freq[:14]))
