"""railscan.py: for each ciphertext line try substitution layer (caesar k / atbash+caesar k) x rail fence (rails 2..14, offset 0)
on the line including spaces; report best parameters per line and best joint parameters over all lines."""
import sys, json, itertools
sys.path.insert(0, __import__('os').path.dirname(__file__))
from common import *

def variants(line):
    for k in range(26):
        yield ('c%d' % k, caesar(line, k))
        yield ('a%d' % k, caesar(atbash(line), k))

def scan(lines, maxr=14, offsets=False, top=8):
    joint = {}
    for li, l in enumerate(lines):
        res = []
        for name, v in variants(l):
            for r in range(2, maxr + 1):
                for off in (range(2 * (r - 1)) if offsets else [0]):
                    d = rail_decrypt(v, r, off)
                    s = qscore(d)
                    res.append((s, name, r, off, d))
                    joint.setdefault((name, r, off), []).append(s * max(1, len(letters(d)) - 3))
        res.sort(reverse=True)
        print('line', li, repr(l))
        for s, name, r, off, d in res[:top]:
            print('   %.2f %s r=%d off=%d %r' % (s, name, r, off, d))
    tot = sorted(((sum(v) / sum(max(1, len(letters(l)) - 3) for l in lines), k) for k, v in joint.items() if len(v) == len(lines)), reverse=True)
    print('joint best:', [(round(s, 2), k) for s, k in tot[:6]])

if __name__ == '__main__':
    lines = json.loads(sys.argv[1])
    scan(lines, offsets=len(sys.argv) > 2)
