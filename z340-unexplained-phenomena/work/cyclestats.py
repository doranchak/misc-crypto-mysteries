"""Homophone-cycle statistics for a reading order, plus the within-letter permutation null."""
import numpy as np, itertools, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def letter_seqs(sym, let, order):
    seqs = {}
    for p in order:
        seqs.setdefault(let[p], []).append(sym[p])
    return seqs

def stats_from_seqs(seqs, homs):
    """homs: letter -> list of homophone symbols (only letters with >=2 homophones count)."""
    lru_hit = lru_n = 0
    rot_hit = rot_n = 0
    p2c = 0; alt_sw = alt_n = 0; rep_hit = rep_n = 0
    for l, s in seqs.items():
        hs = homs[l]
        if len(hs) < 2: continue
        m = len(hs)
        last = {}
        for t, x in enumerate(s):
            if len(last) == m:  # all homophones seen: is x the least recently used?
                lru = min(last, key=last.get)
                lru_n += 1; lru_hit += (x == lru)
            if t >= m:
                rot_n += 1; rot_hit += (s[t - m] == x)
            if t >= 1:
                rep_n += 1; rep_hit += (s[t - 1] == x)
            last[x] = t
        for a, b in itertools.combinations(hs, 2):
            sub = [x for x in s if x == a or x == b]
            if sub.count(a) >= 2 and sub.count(b) >= 2:
                sw = sum(1 for u, v in zip(sub, sub[1:]) if u != v)
                alt_sw += sw; alt_n += len(sub) - 1
                if sw == len(sub) - 1: p2c += 1
    return dict(lru=lru_hit / max(lru_n, 1), rot=rot_hit / max(rot_n, 1), p2c=p2c,
                alt=alt_sw / max(alt_n, 1), rep=rep_hit / max(rep_n, 1))

def null_dist(sym, let, homs, rng, n=2000, order=None):
    """within-letter permutation null; order-independent so use identity order."""
    sym = list(sym); let = list(let)
    idx = {}
    for p, l in enumerate(let): idx.setdefault(l, []).append(p)
    order = order or list(range(len(sym)))
    out = []
    for _ in range(n):
        s2 = sym[:]
        for l, ps in idx.items():
            vals = [sym[p] for p in ps]; rng.shuffle(vals)
            for p, v in zip(ps, vals): s2[p] = v
        out.append(stats_from_seqs(letter_seqs(s2, let, order), homs))
    return {k: np.array([o[k] for o in out]) for k in out[0]}

def zs(obs, null):
    return {k: round(float((obs[k] - null[k].mean()) / null[k].std()), 2) if null[k].std() > 0 else 0.0 for k in obs}
