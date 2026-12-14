"""G = word-space + glyph = phoneme hypothesis: list common English words whose CMUdict pronunciation
(stress stripped) has the same equality pattern as each G-delimited glyph word.
Usage: python3.11 -I patpron.py CMUDICT COUNT_1W"""
import sys, os, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from load import load
def pat(seq):
    m = {}; return tuple(m.setdefault(x, len(m)) for x in seq)
freq = {}
for i, line in enumerate(open(sys.argv[2])):
    w, c = line.split(); freq[w] = int(c)
    if i > 100000: break
bypat = {}
for line in open(sys.argv[1], encoding='latin-1'):
    p = line.split('#')[0].split()
    if not p or '(' in p[0] or p[0] not in freq: continue
    ph = [re.sub(r'\d', '', x) for x in p[1:]]
    bypat.setdefault(pat(ph), []).append((freq[p[0]], p[0]))
for k in bypat: bypat[k].sort(reverse=True)
seen = set()
for nm, t in load():
    cur = []
    for g in t + ['G']:
        if g == 'G':
            if cur and tuple(cur) not in seen:
                seen.add(tuple(cur)); c = bypat.get(pat(cur), [])
                print(len(cur), ' '.join(cur), '->', len(c), [w for _, w in c[:10]])
            cur = []
        else: cur.append(g)
