"""vig.py: periodic Vigenère / Gronsfeld key search with a French 4-gram LM (word spaces kept).
usage: python3 vig.py [--lm bin] [--alpha 26|25] [--restart none|word|sentence|notice] [--pmax 10] [--sign -1|1] [--maxshift 25] TEXT...
Each TEXT is one notice. Letters a-z are enciphered; everything else = word break (punctuation '.?!' = sentence break).
Key positions are optimised by coordinate ascent with random restarts; prints best key per period."""
import sys, re, argparse, random, os
from array import array
ap = argparse.ArgumentParser()
ap.add_argument('--lm', default=os.path.join(os.path.dirname(os.path.abspath(__file__)), 'fr_fig.bin'))
ap.add_argument('--alpha', default='26'); ap.add_argument('--restart', default='none'); ap.add_argument('--pmax', type=int, default=10)
ap.add_argument('--pmin', type=int, default=1); ap.add_argument('--sign', type=int, default=-1); ap.add_argument('--maxshift', type=int, default=25)
ap.add_argument('--restarts', type=int, default=12); ap.add_argument('--show', type=int, default=3)
ap.add_argument('--file', default=None)
ap.add_argument('text', nargs='*')
a = ap.parse_args()
if a.file: a.text = [l.rstrip('\n') for l in open(a.file) if l.strip()]
LM = array('f'); LM.frombytes(open(a.lm, 'rb').read())
AL = 'abcdefghijklmnopqrstuvwxyz' if a.alpha == '26' else 'abcdefghijklmnopqrstuvxyz'
n = len(AL); idx = {c: i for i, c in enumerate(AL)}
# build sequences: list of (letter index or -1 for space), and key position per letter
def prep(texts):
    seq = []
    for t in texts:
        t = t.lower()
        pos = 0
        for ch in t:
            if ch in idx:
                seq.append((idx[ch], pos)); pos += 1
            else:
                if not seq or seq[-1][0] != -1: seq.append((-1, None))
                if a.restart == 'word': pos = 0
                if a.restart == 'sentence' and ch in '.?!;:': pos = 0
        if not seq or seq[-1][0] != -1: seq.append((-1, None))
    return seq
seq = prep(a.text)
def decode(key):
    out = []
    for c, p in seq:
        if c < 0: out.append(26)
        else:
            k = key[p % len(key)]
            out.append(ord(AL[(c + a.sign * k) % n]) - 97)
    return out
def score(x):
    s = 0.0; A = B = C = 26
    for d in x:
        if d == 26 and C == 26: continue
        s += LM[((A*27+B)*27+C)*27+d]; A, B, C = B, C, d
    return s
nl = sum(1 for c, p in seq if c >= 0)
res = []
for p in range(a.pmin, a.pmax + 1):
    best = None
    for r in range(a.restarts):
        key = [random.randrange(a.maxshift + 1) for _ in range(p)]
        cur = score(decode(key)); improved = True
        while improved:
            improved = False
            for i in range(p):
                for k in range(a.maxshift + 1):
                    if k == key[i]: continue
                    old = key[i]; key[i] = k; s = score(decode(key))
                    if s > cur + 1e-9: cur = s; improved = True
                    else: key[i] = old
        if best is None or cur > best[0]: best = (cur, key[:])
    res.append((best[0] / nl, p, best[1]))
    txt = ''.join(' ' if d == 26 else chr(97 + d) for d in decode(best[1]))
    print(f'p={p} score/char={best[0]/nl:.3f} key={best[1]}  {txt[:150]}', flush=True)
