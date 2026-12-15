"""vigdp.py KEY TEXT... : Vigenère (25-letter alphabet, no w, plain = cipher - key) where the key position may
jump (restart) anywhere at a penalty; Viterbi with the no-space French 4-gram LM. Prints best plaintext with
the key position used for each letter. Options: --pen P (jump penalty, default 6), --alpha 25|26, --sign -1|1"""
import sys, os, argparse
from array import array
ap = argparse.ArgumentParser(); ap.add_argument('key'); ap.add_argument('text', nargs='+')
ap.add_argument('--pen', type=float, default=6.0); ap.add_argument('--alpha', default='25'); ap.add_argument('--sign', type=int, default=-1)
ap.add_argument('--beam', type=int, default=3000)
a = ap.parse_args()
LM = array('f'); LM.frombytes(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'fr_fig_nosp.bin'), 'rb').read())
AL = 'abcdefghijklmnopqrstuvxyz' if a.alpha == '25' else 'abcdefghijklmnopqrstuvwxyz'; n = len(AL)
K = [AL.index(c) for c in a.key.lower()]; L = len(K)
def lp(A, B, C, d): return LM[((A*27+B)*27+C)*27+d]
for t in a.text:
    s = [c for c in t.lower() if c in AL]
    st = {(26, 26, 26, None): (0.0, '', '')}
    for c in s:
        ci = AL.index(c); nst = {}
        for (A, B, C, kp), (sc, o, ks) in st.items():
            for nk in range(L):
                pen = 0 if (kp is None and nk == 0) or (kp is not None and nk == (kp + 1) % L) else -a.pen
                p = AL[(ci + a.sign * K[nk]) % n]; d = ord(p) - 97
                ns = sc + pen + lp(A, B, C, d); key = (B, C, d, nk)
                if key not in nst or nst[key][0] < ns: nst[key] = (ns, o + p, ks + str(nk))
        st = dict(sorted(nst.items(), key=lambda kv: -kv[1][0])[:a.beam])
    b = max(st.values(), key=lambda v: v[0])
    print(f'{b[0]:.1f}  {b[1]}\n       {b[2]}')
