"""Ordering tests: is the letter ORDER keyboard-driven? Nulls keep the cipher's own letters.
 null A: shuffle the cipher letters over the same word lengths (5000x)
 null B: English windows of 158 letters, random surjective polyphonic map onto the SAME 14 cipher letters (5000x)
usage: python3.11 -I keyboard_nulls.py <ciphertext.txt> <english_corpus.txt> <out.json>"""
import sys, re, random, json
ct = open(sys.argv[1]).read().lower(); en = open(sys.argv[2]).read().lower()
LEFT = set('qwertasdfgzxcvb')
ROWS = ['qwertyuiop', 'asdfghjkl', 'zxcvbnm']
POS = {c: (r, i + 0.25 * r + (0.25 if r == 2 else 0)) for r, row in enumerate(ROWS) for i, c in enumerate(row)}
def adjacent(a, b):
    (r1, x1), (r2, x2) = POS[a], POS[b]
    return a != b and abs(r1 - r2) <= 1 and abs(x1 - x2) <= 1.0
FING = {}
for r, row in enumerate(ROWS):
    for i, c in enumerate(row): FING[c] = [0, 1, 2, 3, 3, 6, 6, 7, 8, 9][i]
def feats(words):
    big = [(w[i], w[i+1]) for w in words for i in range(len(w)-1)]
    n = len(big)
    return {'alternation': sum((a in LEFT) != (b in LEFT) for a, b in big) / n,
            'same_finger_distinct': sum(FING[a] == FING[b] and a != b for a, b in big) / n,
            'adjacent_keys': sum(adjacent(a, b) for a, b in big) / n,
            'doubles': sum(a == b for a, b in big) / n,
            'index_to_index_cross_hand': sum(FING[a] in (3, 6) and FING[b] in (3, 6) and (a in LEFT) != (b in LEFT) for a, b in big) / n}
cw = re.findall('[a-z]+', ct); obs = feats(cw)
rng = random.Random(5)
letters = [c for w in cw for c in w]; lens = [len(w) for w in cw]
A = []
for _ in range(5000):
    rng.shuffle(letters); it = iter(letters); A.append(feats([''.join(next(it) for _ in range(L)) for L in lens]))
ew = re.findall('[a-z]+', en); syms = sorted(set(letters)); B = []
while len(B) < 5000:
    i = rng.randrange(len(ew) - 80); w = []
    while sum(map(len, w)) < 158: w.append(ew[i]); i += 1
    used = sorted(set(''.join(w)))
    if len(used) < 14: continue
    rng.shuffle(used); m = {used[j]: syms[j] for j in range(14)}
    for u in used[14:]: m[u] = rng.choice(syms)
    B.append(feats([''.join(m[c] for c in x) for x in w]))
out = {'observed': {k: round(v, 3) for k, v in obs.items()}}
for name, N in [('shuffled_cipher_letters', A), ('english_polyphonic_onto_same_14_letters', B)]:
    d = {}
    for k in obs:
        v = [x[k] for x in N]; mu = sum(v) / len(v); sd = (sum((y - mu) ** 2 for y in v) / len(v)) ** .5
        hi = sum(y >= obs[k] for y in v) / len(v); lo = sum(y <= obs[k] for y in v) / len(v)
        d[k] = {'mean': round(mu, 3), 'sd': round(sd, 3), 'p_ge': hi, 'p_le': lo}
    out[name] = d
json.dump(out, open(sys.argv[3], 'w'), indent=1); print(json.dumps(out, indent=1))
