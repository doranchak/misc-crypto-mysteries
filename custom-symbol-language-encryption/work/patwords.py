"""For the G = word-space hypothesis: list common English words matching each G-delimited glyph-word pattern.
Usage: python3.11 -I patwords.py COUNT_1W [topN]"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from load import load
def pat(seq):
    m = {}; return tuple(m.setdefault(x, len(m)) for x in seq)
words = []
for line in open(sys.argv[1]):
    w, c = line.split(); words.append((w, int(c)))
    if len(words) >= 60000: break
bypat = {}
for w, c in words:
    bypat.setdefault(pat(w), []).append(w)
L = load()
seen = set()
for nm, t in L:
    cur = []
    for g in t + ['G']:
        if g == 'G':
            if cur:
                key = tuple(cur)
                if key not in seen:
                    seen.add(key)
                    cand = bypat.get(pat(cur), [])
                    print(len(cur), ' '.join(cur), '->', len(cand), cand[:12])
            cur = []
        else:
            cur.append(g)
