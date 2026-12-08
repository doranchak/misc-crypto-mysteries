"""Hidden-channel test 2: a bit stream in the homophone choices.
(a) Letters with exactly two symbols (L U W F M Y): 2^6 bit assignments.
(b) Every letter with >=2 symbols, bit = "this letter's most-used symbol or not" and
    bit = parity of the symbol's rank by first appearance in the spiral.
Each stream (spiral order, also reversed) is read as 5-bit Bacon (26- and 24-letter),
7-bit and 8-bit ASCII at every offset. Score = best English quadgram score per char
(Bacon) or share of printable letters/space (ASCII); compared with the same search on
streams whose choices are shuffled within each letter. Writes results/layer3_bits.json."""
import itertools, random, math, json, gzip, collections
from layer3_common import *
# quadgram LM from AZdecrypt 4-gram table (26^4 bytes)
import os
NG = os.path.expanduser('~/projects/github/azdecrypt-louiehelm/AZdecrypt/N-grams/4-grams_english_jarlve_reddit_v1912.gz')
Q = gzip.open(NG).read(); assert len(Q) == 26 ** 4
def qscore(s):
    s = [ord(c) - 65 for c in s if 'A' <= c <= 'Z']
    if len(s) < 4: return 0
    return sum(Q[((s[i] * 26 + s[i + 1]) * 26 + s[i + 2]) * 26 + s[i + 3]] for i in range(len(s) - 3)) / (len(s) - 3)
B26 = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ'; B24 = 'ABCDEFGHIKLMNOPQRSTUWXYZ'
def reads(bits):
    out = []
    for rev in (False, True):
        b = bits[::-1] if rev else bits
        for off in range(5):
            v = [int(''.join(map(str, b[i:i + 5])), 2) for i in range(off, len(b) - 4, 5)]
            for alpha, name in ((B26, 'bacon26'), (B24, 'bacon24')):
                s = ''.join(alpha[x] if x < len(alpha) else '' for x in v)
                if len(s) >= 10: out.append((qscore(s), name, rev, off, s))
        for w in (7, 8):
            for off in range(w):
                v = [int(''.join(map(str, b[i:i + w])), 2) for i in range(off, len(b) - w + 1, w)]
                s = ''.join(chr(x) for x in v)
                frac = sum(ch.isalpha() or ch == ' ' for ch in s) / max(1, len(s))
                out.append((frac * 200, f'ascii{w}', rev, off, ''.join(ch if 32 <= ord(ch) < 127 else '·' for ch in s)))
    return out
two = [L for L in HOM if L.isalpha() and len(HOM[L]) == 2]
def streams(ct):
    res = {}
    for assign in itertools.product((0, 1), repeat=len(two)):
        m = {}
        for L, a in zip(two, assign):
            m[HOM[L][0]], m[HOM[L][1]] = a, 1 - a
        res['two:' + ''.join(map(str, assign))] = [m[s] for s in ct if s in m]
    cnt = collections.Counter(ct)
    top = {L: max(HOM[L], key=lambda s: cnt[s]) for L in HOM if L.isalpha() and len(HOM[L]) > 1}
    res['top-symbol'] = [int(s == top[KEY[s]]) for s in ct if KEY[s] in top]
    first = {}
    for s in ct:
        if KEY[s] in top and s not in first: first[s] = sum(1 for t in first if KEY[t] == KEY[s])
    res['first-appearance parity'] = [first[s] % 2 for s in ct if KEY[s] in top]
    return res
def best(ct):
    bb = {'bacon': (-1, None), 'ascii': (-1, None)}
    for name, bits in streams(ct).items():
        for sc, kind, rev, off, s in reads(bits):
            k = 'bacon' if kind.startswith('bacon') else 'ascii'
            if sc > bb[k][0]: bb[k] = (sc, (name, kind, rev, off, s[:60]))
    return bb
real = best(CT)
print('real', {k: (round(v[0], 2), v[1][:4]) for k, v in real.items()})
rng = random.Random(3); null = {'bacon': [], 'ascii': []}
by = collections.defaultdict(list)
for i, s in enumerate(CT): by[KEY[s]].append(i)
for t in range(100):
    ct = CT[:]
    for L, idx in by.items():
        sy = [ct[i] for i in idx]; rng.shuffle(sy)
        for i, s in zip(idx, sy): ct[i] = s
    b = best(ct)
    for k in null: null[k].append(b[k][0])
for k in null:
    v = sorted(null[k]); print(k, 'real', round(real[k][0], 2), 'null mean', round(sum(v) / len(v), 2), 'max', round(v[-1], 2), 'p', (1 + sum(x >= real[k][0] for x in v)) / 101)
json.dump({'two_symbol_letters': two, 'real': {k: [real[k][0], list(real[k][1][:4])] for k in real},
           'null': {k: {'n': 100, 'mean': sum(v) / len(v), 'max': max(v), 'p': (1 + sum(x >= real[k][0] for x in v)) / 101} for k, v in null.items()}},
          open(D / 'results/layer3_bits.json', 'w'), indent=1)
