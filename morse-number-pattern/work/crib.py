import sys, random, math
import numpy as np
sys.path.insert(0, '/Users/doranchak/projects/github/misc-crypto-mysteries/morse-number-pattern/work')
from lm import *
from data import NUMBERS
t = NUMBERS.split()
SPACE = {0: '24', 1: '14', 2: '440'}
lm = LM(corpus())
CRIB = {(2, '97'): 'C', (0, '81'): 'O', (1, '70'): 'N', (2, '26'): 'T', (0, '73'): 'E'}
def anneal_pinned(seq, pins, iters, seed):
    rnd = random.Random(seed)
    seq = np.array(seq); syms = sorted(set(seq[seq > 0].tolist()))
    key = np.zeros(max(syms) + 1, dtype=np.int64)
    free = [s for s in syms if s not in pins]
    pool = [v for v in range(1, 27) if v not in pins.values()]; rnd.shuffle(pool)
    for i, s in enumerate(free): key[s] = pool[i % len(pool)]
    for s, v in pins.items(): key[s] = v
    def sc(k): return lm.score_ids(k[seq] * (seq > 0))
    cur = sc(key); best = (cur, key.copy()); T0 = 1.0; T1 = 0.05
    for it in range(iters):
        T = T0 * (T1 / T0) ** (it / iters)
        a = rnd.choice(free); old = key.copy()
        if rnd.random() < 0.5:
            b = rnd.choice(free); key[a], key[b] = key[b], key[a]
        else:
            v = rnd.choice(pool)
            j = [s for s in free if key[s] == v]
            if j: key[j[0]] = key[a]
            key[a] = v
        new = sc(key)
        if new >= cur or rnd.random() < math.exp((new - cur) / T): cur = new
        else: key = old
        if cur > best[0]: best = (cur, key.copy())
    return best
out = []
for d2 in range(100):
    D = [0, 10, d2]
    labels = {}; seq = []; ok = True; pins = {}
    for i, x in enumerate(t):
        j = i % 3
        if x == SPACE[j]: seq.append(0); continue
        if len(x) == 3: continue
        lab = (int(x) + D[j]) % 100
        s = labels.setdefault(lab, len(labels) + 1); seq.append(s)
        if (j, x) in CRIB:
            v = ord(CRIB[(j, x)]) - 64
            if s in pins and pins[s] != v: ok = False
            pins[s] = v
    if not ok or len(set(pins.values())) != len(pins): continue
    best = max((anneal_pinned(seq, pins, 15000, s) for s in range(12)), key=lambda r: r[0])
    out.append((best[0], d2, text(seq, best[1])))
out.sort(reverse=True)
for o in out[:12]: print(round(o[0], 1), o[1], o[2])
