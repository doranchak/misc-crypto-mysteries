"""wholescan.py: treat the lines as ONE text (joined by ' ', '\n' or ''), try caesar/atbash x rail fence (2..30, all offsets)
and print the best by quadgram score.  usage: wholescan.py '["l1","l2",...]' [top]"""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
from railscan2 import ana_score
lines = json.loads(sys.argv[1]); top = int(sys.argv[2]) if len(sys.argv) > 2 else 10
res = []
for sep in (' ', '\n', ''):
    t0 = sep.join(lines)
    for name in ['c%d' % k for k in range(26)] + ['a%d' % k for k in range(26)]:
        k = int(name[1:]); t = caesar(t0, k) if name[0] == 'c' else caesar(atbash(t0), k)
        for r in range(2, 31):
            if r >= len(t): break
            for off in range(2 * (r - 1)):
                d = rail_decrypt(t, r, off)
                res.append((qscore(d), repr(sep), name, r, off, d))
res.sort(key=lambda x: -x[0])
for x in res[:top]: print('%.2f sep=%s %s r=%d off=%d %r' % x)
