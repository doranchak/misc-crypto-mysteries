"""anasolve.py: for a ciphertext (lines), try every substitution layer (caesar k / atbash+caesar k), score it by the share of
word letters whose sorted letters match an English dictionary word (anagram-tolerant), print the best layers and, for each
word, its dictionary anagrams.  usage: anasolve.py '["line1",...]' [nlayers]"""
import sys, os, json, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'data')
WL = [l.split()[0].upper() for l in open(os.path.join(D, 'count_1w_top50k.txt'))][:40000]
RANK = {w: i for i, w in enumerate(WL)}
ANA = {}
for w in WL:
    if len(w) == 1 and w not in ('A', 'I'): continue
    ANA.setdefault(''.join(sorted(w)), []).append(w)

def layer(t, name):
    k = int(name[1:])
    return caesar(t, k) if name[0] == 'c' else caesar(atbash(t), k)

def score(t):
    ws = [w for w in re.findall('[A-Z]+', t.upper())]
    tot = sum(len(w) for w in ws)
    return sum(len(w) for w in ws if ''.join(sorted(w)) in ANA) / tot if tot else 0

if __name__ == '__main__':
    lines = json.loads(sys.argv[1]); nl = int(sys.argv[2]) if len(sys.argv) > 2 else 3
    whole = ' '.join(lines)
    names = ['c%d' % k for k in range(26)] + ['a%d' % k for k in range(26)]
    print('whole-text layers:', [(round(score(layer(whole, n)), 2), n) for n in sorted(names, key=lambda n: -score(layer(whole, n)))[:nl]])
    for l in lines:
        best = sorted(names, key=lambda n: -score(layer(l, n)))[:nl]
        print('line', repr(l))
        for n in best:
            t = layer(l, n)
            sol = [(w, ANA.get(''.join(sorted(w)), ['?'])[:4]) for w in re.findall('[A-Z]+', t.upper())]
            print('   %s %.2f %s' % (n, score(t), ' | '.join('%s:%s' % (w, '/'.join(a)) for w, a in sol)))
