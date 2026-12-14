"""Word-level cryptogram solver for the 'G = word space, glyph = letter' hypothesis.
Score = sum over G-delimited words of log10 P(word) (Norvig count_1w; OOV = floor), minus a penalty per extra
homophone.  Simulated annealing over glyph->letter keys.  Usage: python3.11 -I wordsolve.py COUNT_1W RESTARTS [fix=GLYPH:l,...]"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from load import load
cnt = {}
for i, line in enumerate(open(sys.argv[1])):
    w, c = line.split(); cnt[w] = int(c)
    if i >= 200000: break
tot = sum(cnt.values())
LP = {w: math.log10(c / tot) for w, c in cnt.items()}
OOV = -13.0
words = []
for nm, t in load():
    cur = []
    for g in t + ['G']:
        if g == 'G':
            if cur: words.append(tuple(cur))
            cur = []
        else: cur.append(g)
glyphs = sorted({g for w in words for g in w})
fix = {}
if len(sys.argv) > 3:
    for kv in sys.argv[3].split(','):
        g, l = kv.split(':'); fix[g] = l
AL = 'abcdefghijklmnopqrstuvwxyz'
def score(key):
    s = 0.0
    for w in words:
        s += LP.get(''.join(key[g] for g in w), OOV)
    used = {}
    for g in glyphs: used[key[g]] = used.get(key[g], 0) + 1
    s -= 1.5 * sum(v - 1 for v in used.values())
    return s
def anneal(rng, iters=60000):
    key = {g: fix.get(g, rng.choice(AL)) for g in glyphs}
    free = [g for g in glyphs if g not in fix]
    cur = score(key); best = (cur, dict(key))
    for it in range(iters):
        T = 3.0 * (1 - it / iters) + 0.05
        g = rng.choice(free); old = key[g]
        if rng.random() < 0.5:
            key[g] = rng.choice(AL)
            new = score(key)
            if new >= cur or rng.random() < math.exp((new - cur) / T): cur = new
            else: key[g] = old
        else:
            h = rng.choice(free); key[g], key[h] = key[h], key[g]
            new = score(key)
            if new >= cur or rng.random() < math.exp((new - cur) / T): cur = new
            else: key[g], key[h] = key[h], key[g]
        if cur > best[0]: best = (cur, dict(key))
    return best
res = []
for r in range(int(sys.argv[2])):
    sc, key = anneal(random.Random(r))
    res.append((sc, key))
res.sort(key=lambda x: -x[0])
for sc, key in res[:5]:
    print(round(sc, 2), ' | '.join(''.join(key[g] for g in w) for w in words))
    print('   ', ' '.join(f'{g}={key[g]}' for g in glyphs))
