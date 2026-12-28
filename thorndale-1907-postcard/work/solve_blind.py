"""Blind check: recover the substitution from the glyph transcription alone
(no cribs), by simulated annealing over glyph->letter maps.
Score = word-dictionary log-probability (Norvig count_1w top 50k) + 0.3 * quadgrams.
Data files are read from sibling folders of this repo (not copied, to keep the
folder small): count_1w_top50k.txt (from https://norvig.com/ngrams/count_1w.txt)
and an English quadgram table quad_en.npy (log10 probs, index ABCD base 26)."""
import json, math, random, sys
import numpy as np
REPO = __file__.rsplit('/thorndale-1907-postcard/', 1)[0]
words = {}
tot = 0
for line in open(REPO + '/yardley-mi8-mexico-city-cryptogram/work/count_1w_top50k.txt'):
    w, c = line.split('\t'); words[w.upper()] = int(c); tot += int(c)
wlp = {w: math.log10(c / tot) for w, c in words.items()}
Q = np.load(REPO + '/lamplighters-league-cipher/work/quad_en.npy').astype(np.float64)
T = json.load(open('results/transcription.json'))
cw = []          # cipher words as lists of glyph ids (apostrophe dropped)
cur = []
for l in T['lines']:
    for t in l['tokens']:
        if t['kind'] == 'g': cur.append(t['id'])
        elif t['id'] == "'": continue
        else:
            if cur: cw.append(cur); cur = []
    if cur: cw.append(cur); cur = []   # a line end is a word end
if cur: cw.append(cur)
REV = '--reversed' in sys.argv
if REV:
    cw = [w[::-1] for w in cw[::-1]]
types = sorted({g for w in cw for g in w})
ix = {g: i for i, g in enumerate(types)}
cwi = [[ix[g] for g in w] for w in cw]
A = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ'
def score(key):
    s = 0.0
    for w in cwi:
        p = ''.join(A[key[i]] for i in w)
        s += wlp.get(p, -10.0 - 1.0 * len(p))
        for j in range(len(p) - 3):
            s += 0.3 * Q[((key[w[j]]*26 + key[w[j+1]])*26 + key[w[j+2]])*26 + key[w[j+3]]]
    return s
def anneal(seed, iters=60000):
    rnd = random.Random(seed)
    key = [rnd.randrange(26) for _ in types]
    s = score(key); best = (s, key[:])
    for it in range(iters):
        Tt = 3.0 * (1 - it / iters) + 0.05
        k2 = key[:]
        if rnd.random() < 0.5:
            k2[rnd.randrange(len(types))] = rnd.randrange(26)
        else:
            a, b = rnd.sample(range(len(types)), 2); k2[a], k2[b] = k2[b], k2[a]
        s2 = score(k2)
        if s2 > s or rnd.random() < math.exp((s2 - s) / Tt):
            key, s = k2, s2
            if s > best[0]: best = (s, key[:])
    return best
truth = {g: v[1] for g, v in T['glyphs'].items()}
res = []
NSEED = int([a for a in sys.argv[1:] if a.isdigit()][0]) if any(a.isdigit() for a in sys.argv[1:]) else 12
for seed in range(NSEED):
    s, key = anneal(seed)
    agree = sum(A[key[ix[g]]] == truth[g] for g in types)
    res.append((s, seed, agree, ''.join(A[k] for k in key)))
    print(f'seed {seed:2d}  score {s:9.2f}  glyph types matching the reading: {agree}/{len(types)}')
res.sort(reverse=True)
s, seed, agree, keystr = res[0]
key = [A.index(c) for c in keystr]
plain = ' '.join(''.join(A[key[i]] for i in w) for w in cwi)
truth_key = [A.index(truth[g]) for g in types]
out = {'types': types, 'best_seed': seed, 'best_score': s, 'best_key': keystr,
       'agree': agree, 'n_types': len(types), 'truth_score': score(truth_key),
       'runs': [{'seed': r[1], 'score': r[0], 'agree': r[2]} for r in sorted(res, key=lambda r: r[1])]}
json.dump(out, open('results/blind_solve' + ('_reversed' if REV else '') + '.json', 'w'), indent=1)
if not REV:   # the reversed run gives gibberish; keep only its scores
    open('results/blind_solve_best.txt', 'w').write(plain + '\n')
print('truth score', round(score(truth_key), 2), ' best', round(s, 2), ' agree', agree)
