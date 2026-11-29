"""Reading-order and transposition tests (each combined with a monoalphabetic substitution).
usage: python transposition_tests.py <lang> <out.json>
Word-level (visible gaps kept): as written, every word reversed, boustrophedon (2 parities),
  per-word anagram (any letter order inside words); nulls = glyphs shuffled across positions.
Whole-text (gaps ignored, 76 glyphs): reading order, reversed, boustrophedon, bottom-to-top,
  columnar (unkeyed widths 2-19, keyed widths 3-6 pre-filtered), rail fence 2-8, decimation;
  null = random permutations of the same 76 glyphs."""
import sys, json, math, random, itertools, time
sys.path.insert(0, __import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from solve_lib import *

lang, out = sys.argv[1], sys.argv[2]
m = load(lang)
L = lines_words()
res = {'lang': lang, 'word': [], 'cont': [], 'null_word': {}, 'null_cont': []}

# ---------------- word level
def wl_variant(name, lines):
    words = [w for ln in lines for w in ln]
    sc, dec = sa_words(m, words, 'plain', restarts=40)
    res['word'].append({'name': name, 'mode': 'plain', 'score': sc, 'decode': dec}); print(name, round(sc, 1), dec, flush=True)
wl_variant('as written', L)
wl_variant('every word reversed', [[w[::-1] for w in ln] for ln in L])
wl_variant('boustrophedon, even lines reversed', [[w[::-1] for w in ln] if i % 2 else ln for i, ln in enumerate(L)])
wl_variant('boustrophedon, odd lines reversed', [ln if i % 2 else [w[::-1] for w in ln] for i, ln in enumerate(L)])
words = [w for ln in L for w in ln]
sc, dec = sa_words(m, words, 'anagram', restarts=80, iters=20000)
res['word'].append({'name': 'letters in any order inside each word (anagram)', 'mode': 'anagram', 'score': sc, 'decode': dec}); print('anagram', round(sc, 1), dec, flush=True)

allg = list(''.join(words))
for mode, nn, kw in [('plain', 12, dict(restarts=40)), ('anagram', 8, dict(restarts=80, iters=20000))]:
    scores = []
    for k in range(nn):
        r = random.Random(100 + k); g = allg[:]; r.shuffle(g)
        ws, i = [], 0
        for w in words: ws.append(''.join(g[i:i + len(w)])); i += len(w)
        scores.append(sa_words(m, ws, mode, seed=k + 5, **kw)[0])
    res['null_word'][mode] = scores; print('null', mode, [round(s, 1) for s in scores], flush=True)

# ---------------- whole text
seq = ''.join(words); n = len(seq)
def inv(P):
    Q = [0] * len(P)
    for i, p in enumerate(P): Q[p] = i
    return Q
def columnar(w, order=None):
    order = order or list(range(w))
    return [r * w + c for c in order for r in range((n + w - 1) // w) if r * w + c < n]
def rail(k):
    pat = list(range(k)) + list(range(k - 2, 0, -1)); rails = [[] for _ in range(k)]
    for i in range(n): rails[pat[i % len(pat)]].append(i)
    return [i for r in rails for i in r]
def rep_stat(s):
    b = collections.Counter(s[i:i+2] for i in range(len(s) - 1)); t = collections.Counter(s[i:i+3] for i in range(len(s) - 2))
    return sum(v - 1 for v in b.values() if v > 1) + 3 * sum(v - 1 for v in t.values() if v > 1)

cands = []
cands.append(('reading order', list(range(n))))
cands.append(('reversed', list(range(n))[::-1]))
offs, k = [], 0
for ln in L:
    ll = len(''.join(ln)); offs.append(list(range(k, k + ll))); k += ll
cands.append(('boustrophedon, even lines reversed', [i for j, o in enumerate(offs) for i in (o[::-1] if j % 2 else o)]))
cands.append(('boustrophedon, odd lines reversed', [i for j, o in enumerate(offs) for i in (o if j % 2 else o[::-1])]))
cands.append(('lines bottom-to-top', [i for o in offs[::-1] for i in o]))
for w in range(2, 20):
    P = columnar(w); cands += [(f'columnar w={w} (read columns)', P), (f'columnar w={w} (inverse)', inv(P))]
for kk in range(2, 9):
    P = rail(kk); cands += [(f'rail fence {kk} (decrypt)', inv(P)), (f'rail fence {kk} (encrypt)', P)]
for d in range(2, n):
    if math.gcd(d, n) == 1: cands.append((f'every {d}th glyph', [(i * d) % n for i in range(n)]))
# keyed columnar 3..6: pre-filter by substitution-invariant repeat statistic, keep top 24
keyed = []
for w in range(3, 7):
    for order in itertools.permutations(range(w)):
        if list(order) == list(range(w)): continue
        P = columnar(w, list(order))
        for nm, Q in ((f'keyed columnar w={w} key={"".join(map(str, order))}', P), (f'keyed columnar w={w} key={"".join(map(str, order))} (inverse)', inv(P))):
            keyed.append((rep_stat(''.join(seq[i] for i in Q)), nm, Q))
keyed.sort(key=lambda x: -x[0])
cands += [(nm, Q) for _, nm, Q in keyed[:24]]
res['keyed_prefilter'] = {'n_candidates': len(keyed), 'top_stat': keyed[0][0], 'reading_order_stat': rep_stat(seq)}

rng = random.Random(9)
null_stats = []
for k in range(300):
    s = list(seq); rng.shuffle(s); null_stats.append(rep_stat(''.join(s)))
res['rep_stat_null'] = null_stats
for nm, P in cands:
    s = ''.join(seq[i] for i in P)
    sc, dec = sa_cont(m, s, restarts=8, iters=40000, T0=10, Tmin=0.2)
    res['cont'].append({'name': nm, 'score': sc, 'decode': dec, 'rep_stat': rep_stat(s)})
    print('cont', nm, round(sc, 1), dec, flush=True)
for k in range(30):
    s = list(seq); random.Random(500 + k).shuffle(s)
    sc, dec = sa_cont(m, ''.join(s), restarts=8, iters=40000, T0=10, Tmin=0.2, seed=k + 3)
    res['null_cont'].append(sc)
print('null cont', [round(x, 1) for x in res['null_cont']], flush=True)
json.dump(res, open(out, 'w'), ensure_ascii=False, indent=1)
