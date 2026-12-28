"""Cipher 64: 8x8 letter grid read along a knight's tour; beam search over knight paths with quadgram score,
plus Beverley's 1848 semi-magic tour under the 8 board symmetries."""
import sys, os, numpy as np; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import Q, qscore, idx
G = ["WAISSEEN", "GPTOHITU", "RHNCHQKR", "OADSGPAD", "IIOIVOHI", "MSORTOER", "HSTUFECT", "IRTCNSER"]
open(os.path.dirname(os.path.abspath(__file__))+'/../src/ct/64.txt', 'w').write('\n'.join(G)+'\n')
bev = [[1,30,47,52,5,28,43,54],[48,51,2,29,44,53,6,27],[31,46,49,4,25,8,55,42],[50,3,32,45,56,41,26,7],
       [33,62,15,20,9,24,39,58],[16,19,34,61,40,57,10,23],[63,14,17,36,21,12,59,38],[18,35,64,13,60,37,22,11]]
def syms(M):
    M = np.array(M); out = []
    for k in range(4):
        R = np.rot90(M, k); out += [R, R.T]
    return out
for S in syms(bev):
    pos = {int(S[r, c]): (r, c) for r in range(8) for c in range(8)}
    for rev in (0, 1):
        seq = [pos[i] for i in (range(1, 65) if not rev else range(64, 0, -1))]
        t = ''.join(G[r][c] for r, c in seq)
        print(round(qscore(t), 2), t)
