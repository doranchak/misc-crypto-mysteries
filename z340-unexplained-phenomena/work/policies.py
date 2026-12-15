"""Homophone-selection policies, applied to Zodiac's transposed plaintext grid with his own key.
Each policy returns a 340-symbol list (cipher order)."""
import numpy as np, os, sys, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import z340lib as z
LET = list(z.P)
HOMS = {l: list(h) for l, h in z.HOMS.items()}
WT = {l: [z.C.count(s) for s in hs] for l, hs in HOMS.items()}   # Zodiac's actual usage counts
ROWORDER = list(range(340))

def _choice(rng, opts, wts=None):
    if wts is None: return opts[rng.randrange(len(opts))]
    return rng.choices(opts, weights=wts)[0]

def uniform(rng, weighted=False, order=ROWORDER):
    out = [None] * 340
    for p in order:
        l = LET[p]; out[p] = _choice(rng, HOMS[l], WT[l] if weighted else None)
    return out

def count_perm(rng):
    out = [None] * 340
    for l, hs in HOMS.items():
        cells = [p for p in range(340) if LET[p] == l]
        vals = [z.C[p] for p in cells]; rng.shuffle(vals)
        for p, v in zip(cells, vals): out[p] = v
    return out

def cycle(rng, order=ROWORDER, noise=0.0):
    """strict rotation per letter in the given writing order (random start and rotation order)."""
    rot = {l: rng.sample(hs, len(hs)) for l, hs in HOMS.items()}
    ptr = {l: rng.randrange(len(hs)) for l, hs in HOMS.items()}
    out = [None] * 340
    for p in order:
        l = LET[p]
        if noise and rng.random() < noise:
            out[p] = _choice(rng, HOMS[l]); continue
        out[p] = rot[l][ptr[l] % len(rot[l])]; ptr[l] += 1
    return out

def row_avoid(rng, weighted=False, lru=False, prev_row=False, order=ROWORDER):
    """write the final grid row by row; for each letter prefer homophones not yet used for it in the current row
    (and optionally the previous row). Among allowed: uniform / weighted / least-recently-used."""
    out = [None] * 340
    last = {}
    t = 0
    for p in order:
        r = p // 17; l = LET[p]; hs = HOMS[l]
        used = {out[q] for q in range(r * 17, r * 17 + 17) if out[q] is not None and LET[q] == l}
        if prev_row and r > 0:
            used |= {out[q] for q in range((r - 1) * 17, r * 17) if out[q] is not None and LET[q] == l}
        allowed = [h for h in hs if h not in used] or hs
        if lru:
            m = min(last.get(h, -1) for h in allowed)
            cands = [h for h in allowed if last.get(h, -1) == m]
            x = _choice(rng, cands)
        elif weighted:
            x = _choice(rng, allowed, [WT[l][hs.index(h)] for h in allowed])
        else:
            x = _choice(rng, allowed)
        out[p] = x; last[x] = t; t += 1
    return out

def window_avoid(rng, w=17, order=ROWORDER, weighted=False):
    """sliding window in writing order: avoid the homophones used for this letter in the last w cells written."""
    out = [None] * 340; hist = []
    for p in order:
        l = LET[p]; hs = HOMS[l]
        used = {out[q] for q in hist[-w:] if LET[q] == l}
        allowed = [h for h in hs if h not in used] or hs
        out[p] = _choice(rng, allowed, [WT[l][hs.index(h)] for h in allowed] if weighted else None)
        hist.append(p)
    return out

POLICIES = {
    'uniform random': lambda rng: uniform(rng),
    'random, Zodiac\'s usage weights': lambda rng: uniform(rng, True),
    'random permutation of actual symbols (null)': count_perm,
    'strict cycling, cipher-row order': lambda rng: cycle(rng),
    'strict cycling, plaintext order': lambda rng: cycle(rng, z.PT_ORDER),
    'cycling 50% noise, cipher order': lambda rng: cycle(rng, noise=0.5),
    'row-avoid, uniform': lambda rng: row_avoid(rng),
    'row-avoid, usage weights': lambda rng: row_avoid(rng, weighted=True),
    'row-avoid + LRU (cycle, skip row dups)': lambda rng: row_avoid(rng, lru=True),
    'row + previous-row avoid, uniform': lambda rng: row_avoid(rng, prev_row=True),
    'row + previous-row avoid, weights': lambda rng: row_avoid(rng, weighted=True, prev_row=True),
    'sliding 17-window avoid, cipher order': lambda rng: window_avoid(rng, 17),
    'sliding 17-window avoid, plaintext order': lambda rng: window_avoid(rng, 17, z.PT_ORDER),
}
