"""Null model: keep plaintext, transposition and key fixed; permute each letter's homophones
among that letter's cells (preserves every symbol's count). Vectorised generator."""
import numpy as np, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import z340lib as z
SYMS = sorted(z.KEY)
SID = {s: i for i, s in enumerate(SYMS)}
LET = sorted(z.HOMS)
LID = {l: i for i, l in enumerate(LET)}
CS = np.array([SID[s] for s in z.C])          # symbol id per cipher cell
PL = np.array([LID[l] for l in z.P])          # letter id per cipher cell
GROUPS = [np.where(PL == i)[0] for i in range(len(LET))]

def perm_symbols(rng, n, base=CS):
    """n x 340 array of symbol ids, homophones shuffled within letter."""
    out = np.empty((n, 340), dtype=np.int16)
    out[:] = base
    for g in GROUPS:
        if len(g) < 2: continue
        vals = base[g]
        # independent shuffles per row
        idx = np.argsort(rng.random((n, len(g))), axis=1)
        out[:, g] = vals[idx]
    return out

def uniform_symbols(rng, n):
    """homophone chosen uniformly from the letter's homophone set (counts not preserved)."""
    out = np.empty((n, 340), dtype=np.int16)
    for i, l in enumerate(LET):
        hs = np.array([SID[s] for s in z.HOMS[l]])
        g = GROUPS[i]
        out[:, g] = hs[rng.integers(0, len(hs), (n, len(g)))]
    return out
