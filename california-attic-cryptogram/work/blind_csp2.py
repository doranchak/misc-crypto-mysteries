"""Blind check 2: all correctly spelled words, including those with overlaid glyphs.
Single glyphs -> exactly one letter; overlaid glyphs (i, star, nine_gt, gt2, odot) -> an
unknown string of 1-3 letters, the same string every time (order-free ligatures like
TH/HT are allowed to read in either order). Different glyphs -> different strings.
Word list: Norvig count_1w.txt top-N (argv[1], argv[2]). Prints top solutions by sum log freq."""
import sys, os, math, re, heapq, itertools
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from transcription import WORDS
wl = sys.argv[1]; topn = int(sys.argv[2])
freq = {}
for k, line in enumerate(open(wl)):
    if k >= topn: break
    w, c = line.split(); freq[w.upper()] = int(c)
LIG = {'i', 'star', 'nine_gt', 'gt2', 'odot'}
SKIP = {'WIL', 'TWENT', 'IDN', 'SAHARA', 'RETRIEVEL', '(struck)', '○', 'THRU'}
T = []; seen = set()
for (l, w, ids, b, n) in WORDS:
    if w in SKIP or tuple(ids) in seen: continue
    seen.add(tuple(ids)); T.append((w.replace("'", ''), tuple(ids)))
print('words used:', [w for w, _ in T])
words = list(freq)
def matches(ids, cand, assign):
    """yield new assignments extending `assign` so that glyph string ids spells cand"""
    def rec(i, pos, a):
        if i == len(ids):
            if pos == len(cand): yield a
            return
        g = ids[i]
        if g in a:
            for s in a[g]:
                if cand.startswith(s, pos): yield from rec(i + 1, pos + len(s), a)
            return
        lens = (1, 2, 3) if g in LIG else (1,)
        for L in lens:
            s = cand[pos:pos + L]
            if len(s) < L: break
            forms = {s, s[::-1]} if g in LIG and L == 2 else {s}
            # distinctness: no other glyph may already read s
            if any(s in v or s[::-1] in v for v in a.values()): continue
            b = dict(a); b[g] = frozenset(forms)
            yield from rec(i + 1, pos + L, b)
    yield from rec(0, 0, assign)
def cands(ids, assign):
    lo = sum(1 if g not in LIG else 1 for g in ids); hi = sum(3 if g in LIG else 1 for g in ids)
    out = []
    for c in words:
        if lo <= len(c) <= hi:
            for a in matches(ids, c, assign):
                out.append((c, a))
    return out
best = []; nodes = [0]
def search(remaining, assign, score, chosen):
    nodes[0] += 1
    if nodes[0] > 200000: return
    if not remaining:
        heapq.heappush(best, (score, tuple(sorted(chosen))))
        if len(best) > 20: heapq.heappop(best)
        return
    # MRV
    opts = [(cands(ids, assign), w, ids) for w, ids in remaining]
    opts.sort(key=lambda o: len(o[0]))
    cl, w, ids = opts[0]
    if not cl: return
    rest = [(w2, i2) for w2, i2 in remaining if i2 != ids]
    for c, a in sorted(cl, key=lambda ca: -freq[ca[0]])[:60]:
        search(rest, a, score + math.log(freq[c]), chosen + [(w, c)])
search(T, {}, 0.0, [])
best.sort(reverse=True)
print('search nodes:', nodes[0], ' complete solutions kept:', len(best))
for s, ch in best:
    print(f'{s:8.1f}  ' + ' '.join(f'{w}={c}' for w, c in ch))
