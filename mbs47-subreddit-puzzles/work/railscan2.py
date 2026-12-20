"""railscan2.py: per line, try (caesar k | atbash+caesar k) x rail fence (2..14 rails, spaces kept, optional extra
leading/trailing spaces) and score each candidate two ways:
  qs  = mean quadgram log-prob (letters only)
  ana = fraction of letters lying in words whose sorted letters match a dictionary word (anagram-tolerant)
usage: railscan2.py '["line1","line2",...]' [top]"""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *

D = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'data')
WL = [l.split()[0].upper() for l in open(os.path.join(D, 'count_1w_top50k.txt'))][:30000]
WS = set(WL)
ANA = set(''.join(sorted(w)) for w in WL if len(w) > 1 or w in ('A', 'I'))

def ana_score(d):
    ws = [w for w in re.split(r'[^A-Za-z]+', d.upper()) if w]
    tot = sum(len(w) for w in ws)
    hit = sum(len(w) for w in ws if ''.join(sorted(w)) in ANA)
    exact = sum(len(w) for w in ws if w in WS and (len(w) > 1 or w in ('A', 'I')))
    return (hit / tot if tot else 0), (exact / tot if tot else 0)

def subs(line):
    for k in range(26):
        yield 'c%d' % k, caesar(line, k)
        yield 'a%d' % k, caesar(atbash(line), k)

def scan_line(line, top=6, pads=True):
    res = []
    variants = [line]
    if pads: variants += [line + ' ', ' ' + line, line + '  ']
    for vi, v0 in enumerate(variants):
        for name, v in subs(v0):
            for r in range(2, 15):
                if r >= len(v): break
                d = rail_decrypt(v, r)
                a, e = ana_score(d)
                res.append((a + e + (qscore(d) + 12) / 4, a, e, qscore(d), name, r, vi, d))
    res.sort(key=lambda x: -x[0])
    return res[:top]

if __name__ == '__main__':
    lines = json.loads(sys.argv[1])
    top = int(sys.argv[2]) if len(sys.argv) > 2 else 6
    for l in lines:
        print('line', repr(l))
        for t, a, e, q, name, r, vi, d in scan_line(l, top):
            print('   tot=%.2f ana=%.2f exact=%.2f q=%.2f %s r=%d pad=%d %r' % (t, a, e, q, name, r, vi, d))
