"""Blind re-run with each letter's key class taken from the blind slip detector in
postmortem.py instead of i mod 3. Two models: 'free' = the first attempt's 3 independent
alphabets (persub.py); 'quag3' = one unknown keyed alphabet K plus 3 shifts
(P = K[(K.index(C) - s) mod 26]), the Quagmire III constraint.
Prints only scores and the fraction of letters equal to the verified plaintext.
Run: /opt/homebrew/bin/python3.11 blind_demo.py [restarts] [free|quag3]"""
import json, math, os, random, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from qg import Q, A
import solve
ct = open(os.path.join(HERE, 'ct.txt')).read().strip()
L = ct.replace('?', ''); n = len(L); t = np.array([A.index(c) for c in L])
PT = np.array([A.index(c) for c in solve.run(ct, 'dec').replace('?', '')])
pm = json.load(open(os.path.join(HERE, '..', 'results', 'postmortem.json')))
ph = pm['blind_phase_per_letter']
cls = np.array([(i + ph[i]) % 3 for i in range(n)])
def sc(keys):
    pt = keys[cls, t]; idx = ((pt[:-3]*26+pt[1:-2])*26+pt[2:-1])*26+pt[3:]
    return Q[idx].sum()
MODEL = sys.argv[2] if len(sys.argv) > 2 else 'quag3'
KICKS = 400
def q3keys(perm, sh):   # build the 3 decryption tables: keys[c, cipher] = plain
    inv = np.argsort(perm)       # inv[letter] = position in K
    return np.array([[perm[(inv[x] - sh[c]) % 26] for x in range(26)] for c in range(3)])
rng = random.Random(7); res = []
PAIRS = [(a, b) for a in range(26) for b in range(a + 1, 26)]
def q3batch(perms, shs):          # perms: m x 26, shs: m x 3 -> m scores
    inv = np.argsort(perms, axis=1)
    y = (inv[:, t] - shs[:, cls]) % 26
    pt = np.take_along_axis(perms, y, axis=1)
    idx = ((pt[:, :-3]*26+pt[:, 1:-2])*26+pt[:, 2:-1])*26+pt[:, 3:]
    return Q[idx].sum(axis=1)
def neighbours(perm, sh):
    P = np.repeat(perm[None], len(PAIRS) + 78, 0); S = np.repeat(np.array(sh)[None], len(PAIRS) + 78, 0)
    for k, (a, b) in enumerate(PAIRS): P[k, a], P[k, b] = perm[b], perm[a]
    for c in range(3):
        for v in range(26): S[len(PAIRS) + c*26 + v, c] = v
    return P, S
def climb(perm, sh):
    cur = q3batch(perm[None], np.array([sh]))[0]
    while True:
        P, S = neighbours(perm, sh); v = q3batch(P, S); k = int(v.argmax())
        if v[k] <= cur + 1e-9: return perm, sh, cur
        perm, sh, cur = P[k].copy(), list(S[k]), v[k]
if MODEL == 'quag3':
  # iterated local search: steepest ascent over all 325 swaps + 78 shift changes,
  # then a random kick (3 swaps + one shift), keep the kick if it climbs higher.
  for restart in range(int(sys.argv[1]) if len(sys.argv) > 1 else 6):
    perm = np.array(rng.sample(range(26), 26)); sh = [rng.randrange(26) for _ in range(3)]
    perm, sh, cur = climb(perm, sh)
    for kick in range(KICKS):
        p2 = perm.copy(); s2 = list(sh)
        for _ in range(3):
            a, b = rng.randrange(26), rng.randrange(26); p2[a], p2[b] = p2[b], p2[a]
        s2[rng.randrange(3)] = rng.randrange(26)
        p2, s2, c2 = climb(p2, s2)
        if c2 > cur: perm, sh, cur = p2, s2, c2
    keys = q3keys(perm, sh); acc = float((keys[cls, t] == PT).mean())
    res.append({'model': 'quag3', 'restart': restart, 'score': round(float(cur)/(n-3), 3), 'letters_correct': round(acc, 3)})
    print(res[-1], flush=True)
for restart in (range(int(sys.argv[1]) if len(sys.argv) > 1 else 6) if MODEL == 'free' else []):
    keys = np.array([rng.sample(range(26), 26) for _ in range(3)]); cur = sc(keys)
    for it in range(80000):
        T = 10.0*(0.02/10.0)**(it/80000)
        c = rng.randrange(3); a = rng.randrange(26); b = rng.randrange(26)
        keys[c, a], keys[c, b] = keys[c, b], keys[c, a]
        ns = sc(keys)
        if ns >= cur or rng.random() < math.exp((ns-cur)/T): cur = ns
        else: keys[c, a], keys[c, b] = keys[c, b], keys[c, a]
    acc = float((keys[cls, t] == PT).mean())
    res.append({'model': 'free', 'restart': restart, 'score': round(float(cur)/(n-3), 3), 'letters_correct': round(acc, 3)})
    print(res[-1], flush=True)
fn = os.path.join(HERE, '..', 'results', 'blind_demo.json')
old = [r for r in (json.load(open(fn)) if os.path.exists(fn) else []) if r.get('model') != MODEL]
json.dump(old + res, open(fn, 'w'), indent=1)
