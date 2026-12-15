"""vigscan.py: try the Vigenère keys known from Müller's solved notices (CEAD, ECAD, BCD, CD; 25/26 letters,
key may restart anywhere at a penalty) on the non-French tokens of every unsolved notice; prints notices whose
best decoding scores well (per-letter log-prob) -> results/vigscan.tsv"""
import sys, os, re
from array import array
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from screen import load_trans, clean
LM = array('f'); LM.frombytes(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'fr_fig_nosp.bin'), 'rb').read())
lex = {}
for l in open('data/lexicon_fr.tsv'):
    w, b, f = l.rstrip('\n').split('\t'); lex[w] = int(b) + 3 * int(f)
def lp(A, B, C, d): return LM[((A*27+B)*27+C)*27+d]
def dp(s, key, AL, pen=6.0, beam=600):
    n = len(AL); K = [AL.index(c) for c in key]; L = len(K)
    st = {(26, 26, 26, None): (0.0, '')}
    for c in s:
        ci = AL.index(c); nst = {}
        for (A, B, C, kp), (sc, o) in st.items():
            for nk in range(L):
                pn = 0 if (kp is None and nk == 0) or (kp is not None and nk == (kp + 1) % L) else -pen
                p = AL[(ci - K[nk]) % n]; d = ord(p) - 97; ns = sc + pn + lp(A, B, C, d); k = (B, C, d, nk)
                if k not in nst or nst[k][0] < ns: nst[k] = (ns, o + p)
        st = dict(sorted(nst.items(), key=lambda kv: -kv[1][0])[:beam])
    return max(st.values(), key=lambda v: v[0])
A25 = 'abcdefghijklmnopqrstuvxyz'; A26 = 'abcdefghijklmnopqrstuvwxyz'
R = load_trans(); out = []
for i in sorted(R):
    t = clean(R[i]['text']).lower()
    toks = [w for w in re.findall(r"[a-z]+", t) if len(w) >= 3 and lex.get(w, 0) < 3]
    s = ''.join(toks)
    if len(s) < 6: continue
    best = None
    for key in ('cead', 'ecad', 'bcd', 'cd'):
        for AL in (A25, A26):
            ss = ''.join(c for c in s if c in AL)
            if len(ss) < 6: continue
            sc, o = dp(ss, key, AL)
            r = (sc / len(ss), key, len(AL), o)
            if best is None or r[0] > best[0]: best = r
    if best: out.append((i, R[i]['date'], R[i]['sig'], round(best[0], 3), best[1], best[2], best[3][:80]))
out.sort(key=lambda r: -r[3])
with open('results/vigscan.tsv', 'w') as f:
    for r in out: f.write('\t'.join(map(str, r)) + '\n')
print(len(out))
