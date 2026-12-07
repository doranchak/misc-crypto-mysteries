"""T2b: multi-word anagrams of EBEORIETEMETHHPITI from common English words (how many exist?)."""
import sys, os, collections, json, itertools
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from z408lib import *
import lm
TOPN = int(os.environ.get('TOPN', 20000)); MAXW = int(os.environ.get('MAXW', 4))
words = []
for line in open(lm.DICT):
    w, lp = line.split('\t'); words.append((float(lp), w))
words.sort(reverse=True)
OK1 = {'A', 'I'}
words = [(lp, w) for lp, w in words[:TOPN] if len(w) > 1 or w in OK1]
tgt = collections.Counter(LASTP)
cand = [(lp, w, collections.Counter(w)) for lp, w in words if not (collections.Counter(w) - tgt)]
cand.sort(key=lambda x: -len(x[1]))
print(len(cand), 'candidate words fit inside the letter multiset')
res = []
def dfs(start, rem, chosen, lp):
    if sum(rem.values()) == 0:
        res.append((lp, tuple(chosen))); return
    if len(chosen) == MAXW: return
    left = sum(rem.values())
    for i in range(start, len(cand)):
        l2, w, c = cand[i]
        if len(w) > left: continue
        if c - rem: continue
        dfs(i, rem - c, chosen + [w], lp + l2)
dfs(0, tgt, [], 0.0)
print(len(res), f'anagram word-sets with <= {MAXW} words from top {TOPN} words')
res.sort(reverse=True)
best = []
for lp, ws in res[:300]:
    orders = set(itertools.permutations(ws))
    texts = [''.join(o) for o in orders]
    sc = lm.score(texts)
    b = max(zip(sc, texts))
    best.append((b[0][0], b[0][3], lp))
best.sort(reverse=True)
for t in best[:25]: print(round(t[0], 1), t[1], round(t[2], 1))
json.dump({'n_candidates': len(cand), 'n_sets': len(res), 'topn': TOPN, 'maxw': MAXW, 'best': best[:60]}, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'results', f'anagram_top{TOPN}_w{MAXW}.json'), 'w'))
