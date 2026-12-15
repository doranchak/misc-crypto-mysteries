"""Classical-cipher tests on the Somerton Man code, each calibrated with planted controls and nulls.

  1. Caesar (26 shifts)
  2. Running key / "one-time pad" from the Rubaiyat (FitzGerald eds 1-5; letters and word-initials) and the KJV,
     three tableau modes (Vigenere P=C-K, Beaufort P=K-C, variant P=C+K), every offset
  3. Periodic Vigenere, periods 1-8 (coordinate-ascent key search)
  4. Monoalphabetic substitution (simulated annealing)
  5. Playfair / transposition structural checks
Scores = mean AZdecrypt 5-gram byte score (higher = more English-like).
Usage: python3 cipher_tests.py <azdecrypt 5-gram .gz> <KJV pg10.txt>   -> ../results/cipher_tests.json
Only scores/keys/offsets are printed; candidate plaintexts are written to ../results/cipher_candidates.txt.
"""
import sys, os, gzip, json, random, re
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import A, VARIANTS, code, initials

H = os.path.dirname(os.path.abspath(__file__)); R = os.path.join(H, '..', 'results')
NG = np.frombuffer(gzip.open(sys.argv[1]).read(), dtype=np.uint8).astype(np.float32)
rng = np.random.default_rng(1948); random.seed(1948)
P26 = 26 ** np.arange(4, -1, -1)

def enc(s): return np.array([A.index(c) for c in s], dtype=np.int64)
def dec(a): return ''.join(A[i] for i in a)
def score_arr(M):
    """M: (n, L) int array -> mean 5-gram score per row"""
    idx = sum(M[:, i:M.shape[1] - 4 + i] * P26[i] for i in range(5))
    return NG[idx].mean(axis=1)
def score(s): return float(score_arr(enc(s)[None, :])[0])

out = {}
cand = open(os.path.join(R, 'cipher_candidates.txt'), 'w')
controls = json.load(open(os.path.join(R, 'controls.json')))
eng44 = controls['prose_text44'][:400]

# reference scores
ref_eng = score_arr(np.array([enc(s) for s in eng44]))
rnd_strings = [''.join(random.choice(A) for _ in range(44)) for _ in range(400)]
ref_rnd = score_arr(np.array([enc(s) for s in rnd_strings]))
out['ref'] = dict(english44_mean=float(ref_eng.mean()), english44_p05=float(np.percentile(ref_eng, 5)),
                  random44_mean=float(ref_rnd.mean()), random44_p99=float(np.percentile(ref_rnd, 99)))
print('reference 5-gram score: English 44-letter mean %.1f (5th pct %.1f); random mean %.1f (99th pct %.1f)' %
      (ref_eng.mean(), np.percentile(ref_eng, 5), ref_rnd.mean(), np.percentile(ref_rnd, 99)))

def null_strings(base, k):
    """within-line permutations of the code: same letters, scrambled order (keeps letter frequencies)."""
    L = VARIANTS[base]; res = []
    for _ in range(k):
        res.append(''.join(''.join(random.sample(x, len(x))) for x in L))
    return res

# ---------------------------------------------------------------- 1. Caesar
res = {}
for v in ['police', 'wikipedia']:
    c = enc(code(v)); M = np.array([(c + s) % 26 for s in range(26)])
    sc = score_arr(M); b = int(sc.argmax())
    res[v] = dict(best_shift=b, best_score=float(sc[b]))
    cand.write(f'Caesar {v} best shift {b}: {dec(M[b])}\n')
out['caesar'] = res
print('Caesar best scores', {k: round(v['best_score'], 1) for k, v in res.items()})

# ---------------------------------------------------------------- 2. running keys
def keystreams():
    ks = {}
    for e in range(1, 6):
        t = open(os.path.join(R, f'rubaiyat_ed{e}.txt')).read()
        ks[f'rub{e}_letters'] = enc(''.join(ch for ch in t.upper() if ch in A))
        ks[f'rub{e}_initials'] = enc(initials(t))
    kjv = open(sys.argv[2], encoding='utf-8', errors='replace').read()
    a = kjv.find('*** START'); kjv = kjv[a:]
    ks['kjv_letters'] = enc(''.join(ch for ch in kjv.upper() if ch in A))
    return ks
KS = keystreams()
MODES = {'vigenere': lambda c, k: (c - k) % 26, 'beaufort': lambda c, k: (k - c) % 26, 'variant': lambda c, k: (c + k) % 26}

def best_running(ct, ks, chunk=200000):
    """max score over all offsets of key stream ks for each mode; returns dict mode->(score, offset)"""
    L = len(ct); res = {}
    n = len(ks) - L
    if n <= 0: return res
    for m, f in MODES.items():
        best = (-1, -1)
        for a in range(0, n, chunk):
            b = min(n, a + chunk)
            idx = np.arange(a, b)[:, None] + np.arange(L)[None, :]
            P = f(ct[None, :], ks[idx])
            sc = score_arr(P); j = int(sc.argmax())
            if sc[j] > best[0]: best = (float(sc[j]), a + j)
        res[m] = best
    return res

rk = {}
ct = enc(code('police'))
for name, ks in KS.items():
    r = best_running(ct, ks)
    rk[name] = {m: dict(score=s, offset=o) for m, (s, o) in r.items()}
    for m, (s, o) in r.items():
        cand.write(f'running-key {name} {m} offset {o} score {s:.1f}: {dec(MODES[m](ct, ks[o:o + len(ct)]))}\n')
out['running_key_police'] = rk
# planted control: an English 44-letter text enciphered with Rubaiyat ed.1 letters at a random offset
pl = []
for t in range(20):
    p = enc(eng44[t]); ks = KS['rub1_letters']; o = int(rng.integers(0, len(ks) - 44)); m = ['vigenere', 'beaufort', 'variant'][t % 3]
    c = {'vigenere': (p + ks[o:o + 44]) % 26, 'beaufort': (ks[o:o + 44] - p) % 26, 'variant': (p - ks[o:o + 44]) % 26}[m]
    r = best_running(c, ks)
    pl.append(dict(mode=m, offset=o, found=r[m][1] == o, score=r[m][0]))
out['running_key_planted'] = dict(n=len(pl), recovered=sum(x['found'] for x in pl), mean_score=float(np.mean([x['score'] for x in pl])))
# null: within-line permutations of the code against the Rubaiyat ed.1 + ed.5 letter streams
nulls = []
for s in null_strings('police', 100):
    c = enc(s); b = -1
    for name in ['rub1_letters', 'rub5_letters']:
        r = best_running(c, KS[name]); b = max(b, max(v[0] for v in r.values()))
    nulls.append(b)
code_best = max(max(v['score'] for v in rk[n].values()) for n in ['rub1_letters', 'rub5_letters'])
out['running_key_null'] = dict(code_best=code_best, null_mean=float(np.mean(nulls)), null_p95=float(np.percentile(nulls, 95)),
                               code_percentile=float((np.array(nulls) < code_best).mean() * 100))
print('running key (Rubaiyat): planted recovered %d/%d; code best %.1f vs null mean %.1f (code at %.0f pct)' %
      (out['running_key_planted']['recovered'], len(pl), code_best, np.mean(nulls), out['running_key_null']['code_percentile']))

# ---------------------------------------------------------------- 3. periodic Vigenere
def vig_search(ct, p, restarts=30, iters=6):
    best = (-1, None)
    for r in range(restarts):
        key = rng.integers(0, 26, p)
        cur = score_arr(((ct - np.resize(key, len(ct))) % 26)[None, :])[0]
        for _ in range(iters):
            improved = False
            for i in range(p):
                M = []
                for k in range(26):
                    kk = key.copy(); kk[i] = k; M.append((ct - np.resize(kk, len(ct))) % 26)
                sc = score_arr(np.array(M)); j = int(sc.argmax())
                if sc[j] > cur + 1e-9: cur = sc[j]; key[i] = j; improved = True
            if not improved: break
        if cur > best[0]: best = (float(cur), key.copy())
    return best
vg = {}
for p in range(1, 9):
    s, k = vig_search(ct, p)
    vg[p] = dict(score=s, key=dec(k))
    cand.write(f'Vigenere period {p} key {dec(k)} score {s:.1f}: {dec((ct - np.resize(k, 44)) % 26)}\n')
out['vigenere_police'] = vg
# planted + null calibration for periods 3..6
cal = {}
for p in [3, 4, 5, 6]:
    rec, ps, ns = 0, [], []
    for t in range(10):
        pt = enc(eng44[100 + t]); key = rng.integers(0, 26, p)
        c = (pt + np.resize(key, 44)) % 26
        s, k = vig_search(c, p, restarts=15)
        ps.append(s); rec += int(np.array_equal(k, key))
    for s0 in null_strings('police', 10):
        s, k = vig_search(enc(s0), p, restarts=15); ns.append(s)
    cal[p] = dict(planted_recovered=rec, planted_mean=float(np.mean(ps)), null_mean=float(np.mean(ns)), null_max=float(np.max(ns)), code=vg[p]['score'])
out['vigenere_calibration'] = cal
print('Vigenere calibration', {p: (c['planted_recovered'], round(c['planted_mean'], 1), round(c['null_mean'], 1), round(c['code'], 1)) for p, c in cal.items()})

# ---------------------------------------------------------------- 4. monoalphabetic substitution (SA)
def mono_sa(ct, iters=20000, restarts=8, T0=6.0):
    best = (-1, None)
    for r in range(restarts):
        key = rng.permutation(26)          # plaintext = key[cipher]
        cur = score_arr(key[ct][None, :])[0]
        bs, bk = cur, key.copy()
        for it in range(iters):
            T = T0 * (1 - it / iters) + 0.05
            i, j = rng.integers(0, 26, 2)
            key[i], key[j] = key[j], key[i]
            s = score_arr(key[ct][None, :])[0]
            if s >= cur or rng.random() < np.exp((s - cur) / T):
                cur = s
                if s > bs: bs, bk = s, key.copy()
            else:
                key[i], key[j] = key[j], key[i]
        if bs > best[0]: best = (float(bs), bk)
    return best
ms, mk = mono_sa(ct)
cand.write(f'mono-sub SA police score {ms:.1f}: {dec(mk[ct])}\n')
pl_s, pl_acc, nl = [], [], []
for t in range(12):
    pt = enc(eng44[200 + t]); perm = rng.permutation(26); c = np.argsort(perm)[pt]  # cipher = inverse
    s, k = mono_sa(c, iters=15000, restarts=6)
    pl_s.append(s); pl_acc.append(float((k[c] == pt).mean()))
for s0 in null_strings('police', 12):
    s, k = mono_sa(enc(s0), iters=15000, restarts=6); nl.append(s)
out['mono_sub'] = dict(code_score=ms, planted_mean_score=float(np.mean(pl_s)), planted_mean_char_accuracy=float(np.mean(pl_acc)),
                       planted_true_score_mean=float(np.mean(score_arr(np.array([enc(s) for s in eng44[200:212]])))),
                       null_mean=float(np.mean(nl)), null_max=float(np.max(nl)),
                       code_percentile_vs_null=float((np.array(nl) < ms).mean() * 100))
print('mono-sub: code best %.1f; planted best %.1f (char acc %.2f); null mean %.1f max %.1f' %
      (ms, np.mean(pl_s), np.mean(pl_acc), np.mean(nl), np.max(nl)))

# ---------------------------------------------------------------- 5. structure checks
pf = {}
for v in ['police', 'wikipedia']:
    s = code(v)
    pairs = [s[i:i + 2] for i in range(0, len(s) - 1, 2)]
    pf[v] = dict(length=len(s), doubled_pairs=[p for p in pairs if p[0] == p[1]],
                 odd_lines=[x for x in VARIANTS[v] if len(x) % 2],
                 per_line_doubled=[x for x in VARIANTS[v] for i in range(0, len(x) - 1, 2) if x[i] == x[i + 1]])
out['playfair'] = pf
json.dump(out, open(os.path.join(R, 'cipher_tests.json'), 'w'), indent=1, default=lambda o: int(o) if isinstance(o, np.integer) else float(o))
print('playfair', pf)
