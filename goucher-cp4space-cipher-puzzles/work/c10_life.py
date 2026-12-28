"""Cipher 10: the 33x61 binary matrix as a Game of Life pattern ('By golly'); run it and look at generations."""
import sys, os, re, numpy as np
from scipy.signal import convolve2d
B = os.path.dirname(os.path.abspath(__file__)) + '/..'
t = open(B+'/src/puzzles/10.txt').read().split('=== COMMENTS')[0]
rows = re.findall(r'^[01]{61}$', t, re.M); print(len(rows))
open(B+'/src/ct/10.txt', 'w').write('\n'.join(rows)+'\n')
M = np.array([[int(c) for c in r] for r in rows])
def run(M, gens, inv=False, pad=200):
    X = np.pad(1-M if inv else M, pad)
    k = np.ones((3, 3)); k[1, 1] = 0; hist = [X]
    for g in range(gens):
        n = convolve2d(X, k, mode='same')
        X = ((n == 3) | ((X == 1) & (n == 2))).astype(int); hist.append(X)
    return hist
if __name__ == '__main__':
    for inv in (False, True):
        h = run(M, 60, inv)
        print('inv' if inv else 'raw', [int(x.sum()) for x in h[:30]])
