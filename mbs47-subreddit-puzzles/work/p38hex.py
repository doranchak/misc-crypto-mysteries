"""p38hex.py: puzzle 38 - pairs read as hex bytes whose hex digits were replaced by letters (q=0, y=2, a..f=A..F assumed);
search all permutations of the remaining digits onto r,s,t,u,v,w,x,z and score the decoded ASCII as English."""
import sys, os, itertools
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import qscore
T = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'results', 'p38_transcription.txt')).read().split()
best = []
for perm in itertools.permutations([1, 3, 4, 5, 6, 7, 8, 9]):
    m = {'q': 0, 'y': 2, 'a': 10, 'b': 11, 'c': 12, 'd': 13, 'e': 14, 'f': 15}
    for L, d in zip('rstuvwxz', perm): m[L] = d
    bs = bytes(m[p[0]] * 16 + m[p[1]] for p in T)
    try: s = bs.decode('latin-1')
    except Exception: continue
    if any(b < 9 or (13 < b < 32) or b > 126 for b in bs): continue
    sc = qscore(s) + (s.count(' ') > 5) * 0
    best.append((sc, perm, s))
best.sort(reverse=True)
for sc, perm, s in best[:3]: print(round(sc, 2), perm, repr(s[:200]))
print(len(best), 'printable mappings')
