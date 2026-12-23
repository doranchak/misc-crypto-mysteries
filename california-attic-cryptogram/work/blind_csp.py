"""Blind check: solve the ligature-free, correctly spelled words as a crossword-style
constraint problem (one letter per glyph, different glyphs -> different letters),
using only a frequency word list (Norvig count_1w.txt, path in argv[1]).
Prints the best-scoring consistent assignments (scores + words only)."""
import sys, os, math, heapq
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from transcription import WORDS
wl = sys.argv[1]; topn = int(sys.argv[2]) if len(sys.argv) > 2 else 40000
freq = {}
for k, line in enumerate(open(wl)):
    if k >= topn: break
    w, c = line.split(); freq[w.upper()] = int(c)
LIG = {'i', 'star', 'nine_gt', 'gt2', 'odot', 'circ', 'struck', 'box'}
targets = [(w, ids) for (l, w, ids, b, n) in WORDS
           if not (set(ids) & LIG) and w not in ('WIL', 'TWENT', 'IDN', 'SAHARA')]
# dedupe identical glyph strings
seen = set(); T = []
for w, ids in targets:
    if tuple(ids) in seen: continue
    seen.add(tuple(ids)); T.append((w, tuple(ids)))
print('words used:', [w for w, _ in T])
bylen = {}
for w in freq: bylen.setdefault(len(w), []).append(w)
def pattern_ok(ids, cand):
    m = {}
    for g, ch in zip(ids, cand):
        if m.setdefault(g, ch) != ch: return False
    return len(set(m.values())) == len(m)
cands = {ids: [c for c in bylen.get(len(ids), []) if pattern_ok(ids, c)] for _, ids in T}
for w, ids in T: print(f'  {w:8s} pattern candidates: {len(cands[ids])}')
best = []  # (score, assignment words)
order = sorted(T, key=lambda t: len(cands[t[1]]))
def rec(k, assign, used, score, chosen):
    if k == len(order):
        heapq.heappush(best, (score, tuple(chosen)))
        if len(best) > 15: heapq.heappop(best)
        return
    w, ids = order[k]
    for c in cands[ids]:
        a2 = dict(assign); u2 = set(used); ok = True
        for g, ch in zip(ids, c):
            if g in a2:
                if a2[g] != ch: ok = False; break
            else:
                if ch in u2: ok = False; break
                a2[g] = ch; u2.add(ch)
        if ok:
            rec(k + 1, a2, u2, score + math.log(freq[c]), chosen + [c])
rec(0, {}, set(), 0.0, [])
best.sort(reverse=True)
names = [w for w, _ in order]
print('solutions kept:', len(best))
for s, ch in best[:10]:
    print(f'{s:8.1f}  ' + ' '.join(f'{n}={c}' for n, c in zip(names, ch)))
