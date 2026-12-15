#!/usr/bin/env python3
"""Small simulated-annealing solver for a simple substitution WITH word breaks kept.

Score = sum of AZdecrypt 'English + spaces' 5-gram log bytes (27-letter alphabet, 27^5 table)
over the text with punctuation turned into spaces. A key maps each cipher symbol to a distinct
letter (a one-to-one simple substitution); a move either swaps the letters of two symbols or gives
a symbol a letter no other symbol uses.

Library use:  solve(cipher_text, table, restarts, iters, seed) -> (best_score, key dict)
"""
import gzip, math, random
import numpy as np

A = 27
SPACE = 26
PUNCT = set(' ,.!?')
W = np.array([A ** 4, A ** 3, A ** 2, A, 1], dtype=np.int64)


def load_table(path):
    with gzip.open(path, 'rb') as f:
        g = np.frombuffer(f.read(), dtype=np.uint8)
    assert g.size == A ** 5, g.size
    return g.astype(np.int32)


def prepare(ct):
    """symbol list + index array; punctuation -> one space; runs of spaces collapsed."""
    s = []
    for c in ct:
        if c in PUNCT:
            if s and s[-1] != ' ':
                s.append(' ')
        else:
            s.append(c)
    s = [' '] + s
    if s[-1] != ' ':
        s.append(' ')
    syms = sorted(set(c for c in s if c != ' '))
    sidx = {c: i for i, c in enumerate(syms)}
    arr = np.array([sidx[c] if c != ' ' else len(syms) for c in s], dtype=np.int64)
    return syms, arr


def score_key(keyarr, arr, G):
    code = keyarr[arr]
    idx = (code[:-4] * W[0] + code[1:-3] * W[1] + code[2:-2] * W[2] + code[3:-1] * W[3] + code[4:] * W[4])
    return int(G[idx].sum())


def solve(ct, G, restarts=8, iters=20000, seed=1, t0=None):
    syms, arr = prepare(ct)
    n = len(syms)
    rng = random.Random(seed)
    L = len(arr)
    if t0 is None:
        t0 = 0.12 * L            # temperature scale matched to summed-byte score differences
    best = (-1, None)
    for r in range(restarts):
        letters = list(range(26))
        rng.shuffle(letters)
        key = np.array(letters[:n] + [SPACE], dtype=np.int64)
        cur = score_key(key, arr, G)
        rbest, rkey = cur, key.copy()
        for it in range(iters):
            T = t0 * (1 - it / iters) + 1e-9
            a = rng.randrange(n)
            newl = rng.randrange(26)
            old = key[a]
            if newl == old:
                continue
            hit = np.nonzero(key[:n] == newl)[0]
            if hit.size:
                b = hit[0]
                key[a], key[b] = newl, old
            else:
                key[a] = newl
            s = score_key(key, arr, G)
            if s >= cur or rng.random() < math.exp((s - cur) / T):
                cur = s
                if cur > rbest:
                    rbest, rkey = cur, key.copy()
            else:
                if hit.size:
                    key[a], key[b] = old, newl
                else:
                    key[a] = old
        if rbest > best[0]:
            best = (rbest, rkey.copy())
    k = {syms[i]: chr(65 + int(best[1][i])) for i in range(n)}
    return best[0], k


def apply_key(ct, key):
    return ''.join(c if c in PUNCT else key.get(c, '?') for c in ct)
