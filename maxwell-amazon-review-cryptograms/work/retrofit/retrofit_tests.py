#!/usr/bin/env python3
"""Was a real ciphertext there first, with the reviews written around it?

If someone had a ciphertext (the output of some cipher) and then wrote Title-Case reviews whose word
initials spell it, the capital string would carry the statistics of that ciphertext, not those of
English word initials: the writer chooses the words, but not the letters. This script tests the
string itself.

  T1  letter fingerprint: is the letter distribution that of word initials, English letters, or the
      output of a cipher family?  (simulated 142-letter samples from 9 families)
  T2  letter order: do consecutive capitals follow the initial-to-initial transitions of English
      (e.g. Of->The, I->Haven't), as natural writing makes them, or are they in arbitrary order?
  T3  cipher battery: Caesar/affine/Atbash, Vigenere/Beaufort/variant (periods 2-12), keyword and
      running keys, columnar transposition (widths 2-8, every key), rail fence, decimation,
      reversal, simple substitution (annealing). Each best score is compared with the same search
      run on 100 natural capital strings of the same length (negative controls) and on planted
      English messages (positive controls).

Inputs   ../data/results.json, ../data/reviews.json, ../data/amazon_initial_stats.json,
         ../data/amazon_titlecase.json, AMAZON_SAMPLE (plain English for positive controls),
         QUADGRAMS (english_quadgrams.txt)
Output   ../data/retrofit_results.json (scores and keys only, no junk decryptions)

Run:  /opt/homebrew/bin/python3.11 -I retrofit_tests.py
"""
import itertools
import json
import math
import os
import re
import sys
import time
from multiprocessing import Pool

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(os.path.dirname(HERE), 'data')
SAMPLE = os.environ.get('AMAZON_SAMPLE', '/private/tmp/claude-501/s/228403149208/scratchpad/amazon_sample.json')
QUADS = os.environ.get('QUADGRAMS', os.path.expanduser('~/projects/github/polyalphabetic/english_quadgrams.txt'))
N_CTRL = int(os.environ.get('N_CTRL', '100'))
N_POS = int(os.environ.get('N_POS', '12'))
PROCS = int(os.environ.get('PROCS', '16'))
AZ = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ'
RARE = set('EJKNQUVXYZ')   # letters that rarely start English words

# ---------------------------------------------------------------- data
results = json.load(open(os.path.join(DATA, 'results.json')))
reviews = json.load(open(os.path.join(DATA, 'reviews.json')))
stats = json.load(open(os.path.join(DATA, 'amazon_initial_stats.json')))
tcase = json.load(open(os.path.join(DATA, 'amazon_titlecase.json')))

EX = {e: results['exhibits'][e]['review_capitals'] for e in 'ABCDE'}
TARGETS = {'A': EX['A'], 'B': EX['B'], 'C': EX['C'], 'D': EX['D'], 'E': EX['E'],
           'E (as posted)': results['exhibits']['E']['posted'].replace(' ', ''),
           'A-E joined': ''.join(EX[e] for e in 'ABCDE')}
card = {r['card']: r for r in reviews}
CHRONO = [39, 37, 36, 35, 34, 31, 29]   # all seven Title-Case reviews, oldest first
TARGETS['all 7, by date'] = ''.join(card[c]['capitals'] for c in CHRONO)
EX_LENGTHS = [len(EX[e]) for e in 'ABCDE']
SEGS = {len(TARGETS['A-E joined']): EX_LENGTHS, len(TARGETS['all 7, by date']): [len(card[c]['capitals']) for c in CHRONO]}
SEG_METHOD = 'Vigenere / Beaufort, same key restarting in each review'

uni = np.array([stats['initial_unigram'][c] for c in AZ], float) + 0.5
P_W = uni / uni.sum()
let = np.array([stats['letters'][c] for c in AZ], float) + 0.5
P_L = let / let.sum()
big = np.array(stats['initial_bigram'], float) + 0.5
P_B = big / big.sum(1, keepdims=True)
LOG_W, LOG_L, LOG_U = np.log2(P_W), np.log2(P_L), math.log2(1 / 26)
LOG_BG = np.log2(P_B) - LOG_W[None, :]           # transition gain over the unigram


def arr(s):
    return np.frombuffer(s.encode(), np.uint8).astype(np.int64) - 65


# natural capital strings written by strangers in Title Case (negative controls)
TC_CAPS = [r['caps'] for r in tcase['reviews'] if len(r['caps']) >= 20]
TC_JOIN = ''.join(TC_CAPS)
ENGLISH = re.sub('[^A-Z]', '', ' '.join(json.load(open(SAMPLE))).upper())
SAMPLE_TEXTS = json.load(open(SAMPLE))

# ---------------------------------------------------------------- quadgrams
_q = np.full(26 ** 4, 0.0, np.float32)
_tot = 0
_rows = []
for line in open(QUADS):
    g, n = line.split()
    _rows.append((g, int(n)))
    _tot += int(n)
_q[:] = math.log10(0.01 / _tot)
for g, n in _rows:
    a, b, c, d = (ord(x) - 65 for x in g)
    _q[((a * 26 + b) * 26 + c) * 26 + d] = math.log10(n / _tot)
Q = _q
del _rows


def qscore(p):
    """mean log10 quadgram probability; p is an int array (n,) or (m, n)."""
    if p.ndim == 1:
        i = ((p[:-3] * 26 + p[1:-2]) * 26 + p[2:-1]) * 26 + p[3:]
        return float(Q[i].mean())
    i = ((p[:, :-3] * 26 + p[:, 1:-2]) * 26 + p[:, 2:-1]) * 26 + p[:, 3:]
    return Q[i].mean(1)


# ---------------------------------------------------------------- cipher simulators
def rand_window(src, n, rng):
    i = int(rng.integers(0, len(src) - n))
    return src[i:i + n]


def enc_affine(p, a, b):
    return (a * p + b) % 26


def enc_vig(p, key, mode='vig'):
    k = np.resize(key, len(p))
    if mode == 'vig':
        return (p + k) % 26
    if mode == 'beau':
        return (k - p) % 26
    return (p - k) % 26          # variant Beaufort


def enc_columnar(p, perm):
    w = len(perm)
    n = len(p)
    out = []
    for col in perm:
        out.extend(range(col, n, w))
    return p[np.array(out)]


def rail_order(n, rails):
    if rails < 2:
        return np.arange(n)
    cyc = 2 * (rails - 1)
    rows = [min(i % cyc, cyc - i % cyc) for i in range(n)]
    return np.array(sorted(range(n), key=lambda i: (rows[i], i)))


def enc_playfair(p, rng):
    letters = [c for c in range(26) if c != 9]          # no J
    sq = list(rng.permutation(letters))
    pos = {c: divmod(i, 5) for i, c in enumerate(sq)}
    p = [8 if c == 9 else int(c) for c in p]
    pairs, i = [], 0
    while i < len(p):
        a = p[i]
        b = p[i + 1] if i + 1 < len(p) else 23
        if a == b:
            b = 23 if a != 23 else 16
            i += 1
        else:
            i += 2
        pairs.append((a, b))
    out = []
    for a, b in pairs:
        (ra, ca), (rb, cb) = pos[a], pos[b]
        if ra == rb:
            out += [sq[ra * 5 + (ca + 1) % 5], sq[rb * 5 + (cb + 1) % 5]]
        elif ca == cb:
            out += [sq[((ra + 1) % 5) * 5 + ca], sq[((rb + 1) % 5) * 5 + cb]]
        else:
            out += [sq[ra * 5 + cb], sq[rb * 5 + ca]]
    return np.array(out)


def initials_window(n, rng):
    """first letters of n consecutive words of ordinary Amazon reviews."""
    out = []
    while len(out) < n:
        t = SAMPLE_TEXTS[int(rng.integers(0, len(SAMPLE_TEXTS)))]
        out += [w[0].upper() for w in re.findall(r"[A-Za-z]+(?:'[A-Za-z]+)*", t)]
    return arr(''.join(out[:n]))


COPRIME = [a for a in range(1, 26, 2) if a != 13]


def family_sample(fam, n, rng):
    if fam == 'natural initials':
        return initials_window(n, rng)
    if fam == 'Title Case by strangers':
        return arr(rand_window(TC_JOIN, n, rng))
    if fam == 'mimic (word-initial odds, random order)':
        return rng.choice(26, n, p=P_W)
    p = arr(rand_window(ENGLISH, n + 20, rng))
    if fam == 'English letters / transposition':
        return p[:n]
    if fam == 'Caesar / affine':
        return enc_affine(p[:n], int(rng.choice(COPRIME)), int(rng.integers(0, 26)))
    if fam == 'simple substitution':
        return rng.permutation(26)[p[:n]]
    if fam == 'Vigenere':
        return enc_vig(p[:n], rng.integers(0, 26, int(rng.integers(4, 13))))
    if fam == 'Playfair':
        return enc_playfair(p, rng)[:n]
    if fam == 'random letters':
        return rng.integers(0, 26, n)
    raise ValueError(fam)


FAMILIES = ['natural initials', 'Title Case by strangers', 'English letters / transposition', 'Caesar / affine',
            'simple substitution', 'Vigenere', 'Playfair', 'random letters', 'mimic (word-initial odds, random order)']


# ---------------------------------------------------------------- T1 letter fingerprint
def fingerprint(a):
    return {'S_init': float((LOG_W[a] - LOG_U).mean()), 'S_letter': float((LOG_L[a] - LOG_U).mean()),
            'rare': float(np.mean([AZ[c] in RARE for c in a])), 'E': int((a == 4).sum())}


def run_t1(rng):
    obs = TARGETS['A-E joined']
    a = arr(obs)
    n = len(a)
    out = {'n': n, 'observed': fingerprint(a), 'families': {}}
    for fam in FAMILIES:
        pts = [fingerprint(family_sample(fam, n, rng)) for _ in range(2000)]
        si = np.array([p['S_init'] for p in pts])
        sl = np.array([p['S_letter'] for p in pts])
        rare = np.array([p['rare'] for p in pts])
        d = si - sl
        d_obs = out['observed']['S_init'] - out['observed']['S_letter']
        out['families'][fam] = {
            'scatter': [[round(float(x), 3), round(float(y), 3)] for x, y in zip(si[:250], sl[:250])],
            'S_init_mean': float(si.mean()), 'S_letter_mean': float(sl.mean()),
            'rare_mean': float(rare.mean()), 'rare_p05': float(np.percentile(rare, 5)),
            'E_mean': float(np.mean([p['E'] for p in pts])),
            'frac_D_ge_obs': float((d >= d_obs).mean()), 'D_mean': float(d.mean()), 'D_sd': float(d.std()),
            'S_init_sd': float(si.std()), 'S_letter_sd': float(sl.std()),
            'frac_Sinit_le_obs': float((si <= out['observed']['S_init']).mean()),
            'frac_Sinit_ge_obs': float((si >= out['observed']['S_init']).mean()),
            'frac_rare_le_obs': float((rare <= out['observed']['rare']).mean())}
    out['observed']['D'] = out['observed']['S_init'] - out['observed']['S_letter']
    # random-relabelling test: how often does a random substitution key line the observed counts up
    # with the word-initial odds as well as the plain letters do?
    cnt = np.bincount(a, minlength=26)
    base = float(cnt @ LOG_W)
    perm_ll = np.array([cnt[rng.permutation(26)] @ LOG_W for _ in range(200000)])
    out['relabel'] = {'observed_ll': base, 'frac_ge': float((perm_ll >= base).mean()), 'trials': len(perm_ll),
                      'best_ll': float(perm_ll.max())}
    # per exhibit
    out['per_exhibit'] = {e: dict(fingerprint(arr(s)), n=len(s)) for e, s in TARGETS.items()}
    return out


# ---------------------------------------------------------------- T2 letter order
def order_gain(parts):
    tot, m = 0.0, 0
    for a in parts:
        if len(a) > 1:
            tot += float(LOG_BG[a[:-1], a[1:]].sum())
            m += len(a) - 1
    return tot / m


def shuffle_p(parts, rng, trials=20000):
    g0 = order_gain(parts)
    ge = 0
    for _ in range(trials):
        sh = [rng.permutation(a) for a in parts]
        ge += order_gain(sh) >= g0
    return g0, (ge + 1) / (trials + 1)


def run_t2(rng):
    parts = [arr(EX[e]) for e in 'ABCDE']
    g0, p0 = shuffle_p(parts, rng)
    out = {'observed_gain': g0, 'observed_p': p0, 'per_exhibit': {}}
    for e in 'ABCDE':
        g, p = shuffle_p([arr(EX[e])], rng, 5000)
        out['per_exhibit'][e] = {'gain': g, 'p': p}
    seven = [arr(card[c]['capitals']) for c in CHRONO]
    out['all7_gain'], out['all7_p'] = shuffle_p(seven, rng, 5000)

    def split(a):
        res, i = [], 0
        for L in EX_LENGTHS:
            res.append(a[i:i + L])
            i += L
        return res

    fam = {}
    for name, gen in [('natural initials', lambda: initials_window(142, rng)),
                      ('Title Case by strangers', lambda: arr(rand_window(TC_JOIN, 142, rng))),
                      ('mimic (word-initial odds, random order)', lambda: rng.choice(26, 142, p=P_W)),
                      ('English letters / transposition', lambda: arr(rand_window(ENGLISH, 142, rng))),
                      ('random letters', lambda: rng.integers(0, 26, 142))]:
        gains = np.array([order_gain(split(gen())) for _ in range(3000)])
        fam[name] = {'mean': float(gains.mean()), 'sd': float(gains.std()),
                     'frac_ge_obs': float((gains >= g0).mean()),
                     'hist': np.histogram(gains, bins=36, range=(-0.18, 0.18))[0].tolist()}
    out['families'] = fam
    out['hist_range'] = [-0.18, 0.18]
    # power: how often does natural text pass the shuffle test at p<0.05, and how often does a mimic?
    pw = {}
    for name, gen in [('natural initials', lambda: initials_window(142, rng)),
                      ('mimic (word-initial odds, random order)', lambda: rng.choice(26, 142, p=P_W))]:
        ps = [shuffle_p(split(gen()), rng, 400)[1] for _ in range(150)]
        pw[name] = float(np.mean(np.array(ps) < 0.05))
    out['pass_rate_p05'] = pw
    # transitions that carry the gain in the observed string
    trans = {}
    for a in parts:
        for x, y in zip(a[:-1], a[1:]):
            k = AZ[x] + AZ[y]
            trans[k] = trans.get(k, 0) + 1
    top = sorted(trans.items(), key=lambda kv: -kv[1] * LOG_BG[arr(kv[0][0])[0], arr(kv[0][1])[0]])[:10]
    out['top_transitions'] = [[k, v, round(float(LOG_BG[arr(k[0])[0], arr(k[1])[0]]), 2)] for k, v in top]
    return out


# ---------------------------------------------------------------- T3 cipher battery
KEYWORDS = ['MAXWELL', 'GMAXWELL', 'GHISLAINE', 'GHISLAINEMAXWELL', 'EPSTEIN', 'JEFFREY', 'JEFFREYEPSTEIN',
            'PORTLAND', 'OREGON', 'AMAZON', 'MOSSAD', 'KRYPTOS', 'SECRET', 'PASSWORD', 'TERRAMAR', 'ISABEL',
            'ROBERT', 'ROBERTMAXWELL', 'LITTLESTJAMES', 'ZORRO']
RUNNING = []
for e in 'ABCDE':
    x = results['exhibits'][e]
    for fld in ('headline', 'product'):
        RUNNING.append(re.sub('[^A-Z]', '', x[fld].upper()))
KEYS = [arr(k) for k in KEYWORDS + RUNNING if len(k) >= 3]

_MAPS = {}


def columnar_maps(n):
    """decrypt (inverse) and encrypt index maps for every key of widths 2-8."""
    if n in _MAPS:
        return _MAPS[n]
    _MAPS.clear()
    rows = []
    for w in range(2, 9):
        if w >= n:
            break
        for perm in itertools.permutations(range(w)):
            fwd = []
            for col in perm:
                fwd.extend(range(col, n, w))
            fwd = np.array(fwd)
            inv = np.empty(n, np.int64)
            inv[fwd] = np.arange(n)
            rows.append(fwd)
            rows.append(inv)
    _MAPS[n] = np.array(rows, np.int16)
    return _MAPS[n]


def best_map(c, M, block=8000):
    best, bi = -99.0, -1
    for i in range(0, len(M), block):
        sc = qscore(c[M[i:i + block]])
        j = int(sc.argmax())
        if sc[j] > best:
            best, bi = float(sc[j]), i + j
    return best, bi


def other_maps(n):
    rows = [np.arange(n)[::-1]]
    for r in range(2, 13):
        o = rail_order(n, r)
        inv = np.empty(n, np.int64)
        inv[o] = np.arange(n)
        rows += [o, inv]
    for k in range(2, n):
        if math.gcd(k, n) == 1:
            for s in range(n):
                rows.append((s + k * np.arange(n)) % n)
    return np.array(rows, np.int16)


def vig_hill(c, p, mode, rng, restarts=4, keyidx=None):
    best, bkey = -99.0, None
    n = len(c)
    if keyidx is None:
        keyidx = np.arange(n) % p
    for r in range(restarts):
        key = rng.integers(0, 26, p)
        cur = -99.0
        improved = True
        while improved:
            improved = False
            for j in range(p):
                cand = np.tile(key, (26, 1))
                cand[:, j] = np.arange(26)
                k = cand[:, keyidx]
                if mode == 'vig':
                    pt = (c[None, :] - k) % 26
                elif mode == 'beau':
                    pt = (k - c[None, :]) % 26
                else:
                    pt = (c[None, :] + k) % 26
                sc = qscore(pt)
                i = int(sc.argmax())
                if sc[i] > cur + 1e-9:
                    cur = float(sc[i])
                    key = cand[i].copy()
                    improved = True
        if cur > best:
            best, bkey = cur, key.copy()
    return best, bkey


def mono_sa(c, rng, iters=None, restarts=None):
    if iters is None:
        iters = 12000 if len(c) < 100 else 40000
    if restarts is None:
        restarts = 3 if len(c) < 100 else 5
    present = np.unique(c)
    best, bkey = -99.0, None
    for r in range(restarts):
        key = rng.permutation(26)
        cur = qscore(key[c])
        top, tkey = cur, key.copy()
        n = len(c)
        for it in range(iters):
            T = 2.0 * (0.02 / 2.0) ** (it / iters) / n
            a = int(rng.choice(present))
            b = int(rng.integers(0, 26))
            if a == b:
                continue
            key[a], key[b] = key[b], key[a]
            s = qscore(key[c])
            if s >= cur or rng.random() < math.exp((s - cur) / T):
                cur = s
                if s > top:
                    top, tkey = s, key.copy()
            else:
                key[a], key[b] = key[b], key[a]
        if top > best:
            best, bkey = top, tkey
    return best, bkey


def battery(s, seed, with_keys=False):
    """best mean-log10 quadgram score of each method family on string s."""
    rng = np.random.default_rng(seed)
    c = arr(s)
    n = len(c)
    res = {}
    # Caesar, affine, Atbash
    best = (-99, None)
    for a in COPRIME:
        ainv = pow(a, -1, 26)
        pts = np.array([(ainv * (c - b)) % 26 for b in range(26)])
        sc = qscore(pts)
        i = int(sc.argmax())
        if sc[i] > best[0]:
            best = (float(sc[i]), f'a={a} b={i}')
    atb = qscore(25 - c)
    if atb > best[0]:
        best = (atb, 'Atbash')
    res['Caesar / affine / Atbash'] = best
    # periodic polyalphabetic
    for mode, label in (('vig', 'Vigenere'), ('beau', 'Beaufort'), ('var', 'variant Beaufort')):
        b = (-99, None)
        for p in range(2, min(12, n // 4) + 1):
            sc, key = vig_hill(c, p, mode, rng, restarts=3)
            if sc > b[0]:
                b = (sc, f'period {p} key ' + ''.join(AZ[k] for k in key))
        res[label + ' (periods 2-12)'] = b
    # keyword / running keys
    b = (-99, None)
    for ki, k in enumerate(KEYS):
        kk = np.resize(k, n)
        for mode in ('vig', 'beau', 'var'):
            for off in range(len(k)) if len(k) < 20 else [0]:
                kr = np.roll(kk, -off) if off else kk
                pt = (c - kr) % 26 if mode == 'vig' else ((kr - c) % 26 if mode == 'beau' else (c + kr) % 26)
                sc = qscore(pt)
                if sc > b[0]:
                    b = (sc, f'{mode} key#{ki} offset {off}')
    res['named keys + headline/product running keys'] = b
    if n in SEGS:
        b = (-99, None)
        for mode in ('vig', 'beau', 'var'):
            for p in range(2, 13):
                kidx = np.concatenate([np.arange(L) % p for L in SEGS[n]])
                sc, key = vig_hill(c, p, mode, rng, restarts=3, keyidx=kidx)
                if sc > b[0]:
                    b = (sc, f'{mode} period {p} key ' + ''.join(AZ[k] for k in key))
        res[SEG_METHOD] = b
    # transpositions
    sc, i = best_map(c, columnar_maps(n))
    res['columnar transposition (widths 2-8, all keys)'] = (sc, f'map #{i}')
    sc, i = best_map(c, other_maps(n))
    res['rail fence / decimation / reversal'] = (sc, f'map #{i}')
    # simple substitution
    sc, key = mono_sa(c, rng)
    res['simple substitution (annealing)'] = (sc, 'key ' + ''.join(AZ[k] for k in key))
    if with_keys:
        return res
    return {k: v[0] for k, v in res.items()}


def _job(args):
    kind, s, seed = args
    return kind, len(s), battery(s, seed, with_keys=(kind == 'target'))


def make_positive(n, rng):
    """planted English, enciphered by each family the battery covers. Returns (family_key, ct, pt)."""
    out = []
    for fam in ['Caesar / affine / Atbash', 'Vigenere (periods 2-12)', 'Beaufort (periods 2-12)',
                'named keys + headline/product running keys', 'columnar transposition (widths 2-8, all keys)',
                'rail fence / decimation / reversal', 'simple substitution (annealing)']:
        for _ in range(N_POS):
            p = arr(rand_window(ENGLISH, n, rng))
            if fam.startswith('Caesar'):
                c = enc_affine(p, int(rng.choice(COPRIME)), int(rng.integers(0, 26)))
            elif fam.startswith('Vigenere'):
                c = enc_vig(p, rng.integers(0, 26, int(rng.integers(3, 8))), 'vig')
            elif fam.startswith('Beaufort'):
                c = enc_vig(p, rng.integers(0, 26, int(rng.integers(3, 8))), 'beau')
            elif fam.startswith('named'):
                c = enc_vig(p, KEYS[int(rng.integers(0, len(KEYS)))], 'vig')
            elif fam.startswith('columnar'):
                w = int(rng.integers(3, 9))
                c = enc_columnar(p, list(rng.permutation(w)))
            elif fam.startswith('rail'):
                c = p[rail_order(n, int(rng.integers(2, 8)))]
            else:
                c = rng.permutation(26)[p]
            out.append((fam, ''.join(AZ[x] for x in c)))
    if n in SEGS:
        for _ in range(N_POS):
            p = arr(rand_window(ENGLISH, n, rng))
            key = rng.integers(0, 26, int(rng.integers(3, 9)))
            mode = 'vig' if rng.random() < 0.5 else 'beau'
            parts, i = [], 0
            for L in SEGS[n]:
                parts.append(enc_vig(p[i:i + L], key, mode))
                i += L
            out.append((SEG_METHOD, ''.join(AZ[x] for x in np.concatenate(parts))))
    return out


def run_t3(rng):
    jobs = []
    lengths = sorted({len(s) for s in TARGETS.values()})
    for name, s in TARGETS.items():
        jobs.append(('target', s, int(rng.integers(1 << 30))))
    for n in lengths:
        for _ in range(N_CTRL):
            jobs.append(('ctrl', rand_window(TC_JOIN, n, rng), int(rng.integers(1 << 30))))
    pos_meta = []
    for n in lengths:
        for fam, ct in make_positive(n, rng):
            jobs.append(('pos:' + fam, ct, int(rng.integers(1 << 30))))
    t0 = time.time()
    with Pool(PROCS) as pool:
        res = pool.map(_job, jobs, chunksize=1)
    print('battery jobs', len(jobs), 'in', round(time.time() - t0), 's', file=sys.stderr)
    tgt = {}
    names = list(TARGETS)
    k = 0
    for kind, n, r in res:
        if kind == 'target':
            tgt[names[k]] = r
            k += 1
    ctrl = {}
    pos = {}
    for kind, n, r in res:
        if kind == 'ctrl':
            for m, v in r.items():
                ctrl.setdefault(n, {}).setdefault(m, []).append(v)
        elif kind.startswith('pos:'):
            pos.setdefault(n, {}).setdefault(kind[4:], []).append(r)
    methods = list(tgt['A-E joined'].keys())
    table = {}
    for name, s in TARGETS.items():
        n = len(s)
        row = {}
        for m in methods:
            if m not in tgt[name]:
                continue
            v = tgt[name][m][0]
            cv = np.array(ctrl[n][m])
            row[m] = {'score': round(v, 3), 'key': tgt[name][m][1],
                      'ctrl_p50': round(float(np.median(cv)), 3), 'ctrl_p99': round(float(np.percentile(cv, 99)), 3),
                      'pct': round(float((cv < v).mean() * 100), 1)}
        table[name] = {'n': n, 'methods': row}
    # power: positive control scored above the 99th percentile of the controls for its own method
    power = {}
    for n in lengths:
        power[n] = {}
        for fam, rs in pos.get(n, {}).items():
            thr = float(np.percentile(ctrl[n][fam], 99))
            power[n][fam] = {'detected': float(np.mean([r[fam] > thr for r in rs])),
                             'median_score': round(float(np.median([r[fam] for r in rs])), 3)}
    return {'targets': {k: v for k, v in TARGETS.items()}, 'methods': methods, 'table': table, 'power': power,
            'n_ctrl': N_CTRL, 'n_pos': N_POS, 'lengths': lengths,
            'keys_tried': KEYWORDS + ['headline and product title of each exhibit (running key)'],
            'columnar_keys': {n: int(columnar_maps(n).shape[0] // 2) for n in lengths}}


# ---------------------------------------------------------------- structural notes
def playfair_check():
    out = {}
    for name, s in TARGETS.items():
        dbl = [i for i in range(0, len(s) - 1, 2) if s[i] == s[i + 1]]
        out[name] = {'even_length': len(s) % 2 == 0, 'doubled_pairs_at': dbl, 'has_J': 'J' in s}
    return out


# A real case where word initials WERE a ciphertext: r/Decoders l8vncw "Decote it please", list 1
# (46 word initials = Vigenere, key BEARSKIN; see ../../decote-it-please-initials/).
KNOWN = {'r/Decoders l8vncw list 1 (Vigenere ciphertext hidden as word initials)':
         'ULERXQPNOMSKSXIENCDFUDWETFLFYDEROXYEAXBUPJJLFO'}


def run_known(rng):
    out = {}
    for name, s in KNOWN.items():
        a = arr(s)
        g, p = shuffle_p([a], rng, 20000)
        f = fingerprint(a)
        # where does it sit among natural initials and Vigenere strings of the same length?
        nat = np.array([fingerprint(initials_window(len(a), rng))['S_init'] for _ in range(2000)])
        vig = np.array([fingerprint(family_sample('Vigenere', len(a), rng))['S_init'] for _ in range(2000)])
        out[name] = dict(f, n=len(a), string=s, gain=g, p=p,
                         nat_frac_le=float((nat <= f['S_init']).mean()), vig_frac_ge=float((vig >= f['S_init']).mean()))
    return out


def main():
    rng = np.random.default_rng(20261230)
    t0 = time.time()
    out = {'targets': TARGETS, 'models': {'initials': dict(zip(AZ, map(float, P_W))), 'letters': dict(zip(AZ, map(float, P_L)))}}
    out['t1'] = run_t1(rng)
    print('T1 done', round(time.time() - t0), file=sys.stderr)
    out['t2'] = run_t2(rng)
    print('T2 done', round(time.time() - t0), file=sys.stderr)
    out['playfair'] = playfair_check()
    out['known'] = run_known(np.random.default_rng(46))
    print('known', {k: {kk: (round(vv, 3) if isinstance(vv, float) else vv) for kk, vv in v.items() if kk != 'string'} for k, v in out['known'].items()})
    old = os.path.join(DATA, 'retrofit_results.json')
    if os.environ.get('SKIP_T3') != '1':
        out['t3'] = run_t3(rng)
    elif os.path.exists(old) and 't3' in json.load(open(old)):
        out['t3'] = json.load(open(old))['t3']        # reuse the last battery run
    print('T3 done', round(time.time() - t0), file=sys.stderr)
    json.dump(out, open(os.path.join(DATA, 'retrofit_results.json'), 'w'), indent=0)
    o = out['t1']['observed']
    print('T1 observed', {k: round(v, 3) for k, v in o.items()})
    for f, d in out['t1']['families'].items():
        print(f'  {f:45s} S_init {d["S_init_mean"]:+.3f} S_letter {d["S_letter_mean"]:+.3f} rare {d["rare_mean"]:.3f} '
              f'E {d["E_mean"]:.1f} frac_D>=obs {d["frac_D_ge_obs"]:.4f} Si<=obs {d["frac_Sinit_le_obs"]:.3f} '
              f'Si>=obs {d["frac_Sinit_ge_obs"]:.4f} rare<=obs {d["frac_rare_le_obs"]:.4f}')
    print('  relabel', out['t1']['relabel'])
    t2 = out['t2']
    print('T2 gain', round(t2['observed_gain'], 3), 'p', t2['observed_p'], 'all7', round(t2['all7_gain'], 3), t2['all7_p'])
    for f, d in t2['families'].items():
        print(f'  {f:45s} mean {d["mean"]:+.3f} sd {d["sd"]:.3f} frac>=obs {d["frac_ge_obs"]:.4f}')
    print('  pass rate', t2['pass_rate_p05'], 'per exhibit', {e: round(v['p'], 3) for e, v in t2['per_exhibit'].items()})
    print('  top transitions', t2['top_transitions'])
    if 't3' in out:
        for name, row in out['t3']['table'].items():
            print(name, row['n'], {m[:14]: (v['score'], v['pct']) for m, v in row['methods'].items()})
        print('power', json.dumps(out['t3']['power']))


if __name__ == '__main__':
    main()
