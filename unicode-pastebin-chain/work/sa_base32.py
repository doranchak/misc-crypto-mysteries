"""Simulated annealing: Base32 string whose symbols went through an unknown monoalphabetic substitution.
Hypothesis H1: digits 2-7 keep their standard Base32 values (26-31); the 25 letter-like symbols
(A-Z observed + 't','b') map one-to-one onto values 0-25.  Score = English byte-trigram log-prob
of the decoded bytes (printable ASCII model).
Usage: python3.11 -I sa_base32.py <corpus files...>
"""
import sys, math, random, collections, json

S = 'tLICO43XKtIU63VJMAIUA5NUKZECKtbPKZIBUtbKLTDCAANFUYES2ZNMLHIC443MMTFGGtbFLTFBO4FUUXXCbZNFMTZbYF3ML5FbYDVJKPGGYDVJKPGGYOVLMDCSAANKKLCSbZZPUXTS62VXLAIUbZVXLEIU2ANGKHEC4tbTKPECCtbFLTFBO4FU'
FIX = {d: 26 + i for i, d in enumerate('234567')}
letters = sorted(set(S) - set(FIX))
print('free symbols', len(letters), ''.join(letters))

# --- byte trigram model
txt = b''
for f in sys.argv[1:]:
    t = open(f, 'rb').read()
    t = t.replace(b'\r', b'')
    t = b' '.join(t.split(b'\n'))
    txt += t
txt = bytes(c for c in txt if 32 <= c < 127)
tri = collections.Counter(zip(txt, txt[1:], txt[2:]))
bi = collections.Counter(zip(txt, txt[1:]))
uni = collections.Counter(txt)
N = len(txt)
def lp_table():
    import numpy as np
    T = np.full((128, 128, 128), 0.0)
    pu = np.full(128, 1e-9)
    for c, n in uni.items(): pu[c] = n / N
    pb = np.zeros((128, 128))
    for (a, b), n in bi.items(): pb[a, b] = n
    rowsum = pb.sum(1, keepdims=True); rowsum[rowsum == 0] = 1
    pb = pb / rowsum
    pt = np.zeros((128, 128, 128))
    for (a, b, c), n in tri.items(): pt[a, b, c] = n
    s2 = pt.sum(2, keepdims=True); s2[s2 == 0] = 1
    pt = pt / s2
    P = 0.6 * pt + 0.3 * pb[None, :, :] + 0.1 * pu[None, None, :]
    return np.log(P + 1e-12)
LP = lp_table()

def decode(vals):
    bits = ''.join(format(v, '05b') for v in vals)
    return bytes(int(bits[i:i + 8], 2) for i in range(0, len(bits) - 7, 8))

def score(m):
    vals = [FIX[c] if c in FIX else m[c] for c in S]
    b = decode(vals)
    sc = 0.0
    for i in range(len(b)):
        c = b[i]
        if c >= 128: sc -= 30; continue
        a = b[i - 2] if i >= 2 and b[i - 2] < 128 else 32
        p = b[i - 1] if i >= 1 and b[i - 1] < 128 else 32
        sc += LP[a, p, c]
    return sc, b

def run(seed, iters=60000):
    rnd = random.Random(seed)
    vals = list(range(26))
    rnd.shuffle(vals)
    m = {c: vals[i] for i, c in enumerate(letters)}
    spare = [v for v in range(26) if v not in m.values()]
    cur, _ = score(m)
    best = (cur, dict(m))
    T0 = 0.12 * 115
    for it in range(iters):
        T = T0 * (1 - it / iters) + 0.05
        a = rnd.choice(letters)
        if rnd.random() < 0.1 and spare:
            old = m[a]; m[a] = spare[0]; spare[0] = old
            new, _ = score(m)
            if new >= cur or rnd.random() < math.exp((new - cur) / T): cur = new
            else: spare[0] = m[a]; m[a] = old
        else:
            b2 = rnd.choice(letters)
            if a == b2: continue
            m[a], m[b2] = m[b2], m[a]
            new, _ = score(m)
            if new >= cur or rnd.random() < math.exp((new - cur) / T): cur = new
            else: m[a], m[b2] = m[b2], m[a]
        if cur > best[0]: best = (cur, dict(m))
    return best

if __name__ == '__main__':
    out = []
    for seed in range(int(__import__('os').environ.get('RUNS', '6'))):
        sc, m = run(seed)
        _, b = score(m)
        printable = sum(32 <= x < 127 for x in b)
        print(seed, round(sc, 1), round(sc / 115, 2), 'printable', printable)
        out.append({'seed': seed, 'score': sc, 'map': m, 'text': b.decode('latin-1')})
    out.sort(key=lambda r: -r['score'])
    json.dump(out, open(sys.argv[0].replace('work/sa_base32.py', 'results/sa_h1.json'), 'w'), indent=1)
