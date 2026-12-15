"""lattice.py: Viterbi decode where each cipher letter c may stand for any of c-s, s in SHIFTS (alphabet 26 or 25).
usage: python3 lattice.py --shifts 2,3 [--alpha 26] [--beam 400] [--lm bin] TEXT...   (prints best decoding per line)
Non-letters are copied; spaces are word breaks for the LM."""
import sys, argparse, os
from array import array
ap = argparse.ArgumentParser()
ap.add_argument('--lm', default=os.path.join(os.path.dirname(os.path.abspath(__file__)), 'fr_fig.bin'))
ap.add_argument('--shifts', default='2,3'); ap.add_argument('--alpha', default='26'); ap.add_argument('--beam', type=int, default=400)
ap.add_argument('--file'); ap.add_argument('text', nargs='*')
a = ap.parse_args()
if a.file: a.text = [l.rstrip('\n') for l in open(a.file) if l.strip()]
LM = array('f'); LM.frombytes(open(a.lm, 'rb').read())
AL = 'abcdefghijklmnopqrstuvwxyz' if a.alpha == '26' else 'abcdefghijklmnopqrstuvxyz'
SH = [int(x) for x in a.shifts.split(',')]
def lp(A, B, C, d): return LM[((A*27+B)*27+C)*27+d]
def decode(t):
    # states: dict (A,B,C) -> (score, out list)
    st = {(26, 26, 26): (0.0, [])}
    for ch in t:
        lc = ch.lower()
        if lc in AL:
            i = AL.index(lc); cands = sorted({AL[(i - s) % len(AL)] for s in SH})
            nst = {}
            for (A, B, C), (s, o) in st.items():
                for p in cands:
                    d = ord(p) - 97; ns = s + lp(A, B, C, d); k = (B, C, d)
                    if k not in nst or nst[k][0] < ns: nst[k] = (ns, o + [p.upper() if ch.isupper() else p])
        else:
            nst = {}
            for (A, B, C), (s, o) in st.items():
                if C == 26: k, ns = (A, B, C), s
                else: k, ns = (B, C, 26), s + lp(A, B, C, 26)
                if k not in nst or nst[k][0] < ns: nst[k] = (ns, o + [ch])
        st = dict(sorted(nst.items(), key=lambda kv: -kv[1][0])[:a.beam])
    best = max(st.values(), key=lambda v: v[0])
    return best[0], ''.join(best[1])
for t in a.text:
    s, o = decode(t)
    print(f'{s:.1f}  {o}')
