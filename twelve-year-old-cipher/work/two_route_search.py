"""Two-route transposition search: ciphertext written into an R x C grid along route B, plaintext read along route A.
Scores the Caesar-shifted result with 5-grams (the H/I/U/Y doubling lowers but does not hide the signal)."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
from routes import rows, cols, snake_rows, snake_cols, spiral, transforms
def basic(R, C):
    b = {'rows': rows(R, C), 'cols': cols(R, C), 'snake_rows': snake_rows(R, C), 'snake_cols': snake_cols(R, C),
         'spiral_cw': spiral(R, C, True), 'spiral_ccw': spiral(R, C, False)}
    out = {}
    for nm, o in b.items():
        for tn, t in transforms(o, R, C).items():
            out[nm + '/' + tn] = t
            out[nm + '/' + tn + '/rev'] = t[::-1]
    return out
def search(s, top=5):
    n = len(s); res = []
    for R in range(2, n):
        if n % R: continue
        C = n // R
        if R < 4 or C < 4: continue
        routes = basic(R, C)
        for bn, b in routes.items():
            if not bn.startswith(('rows/id', 'snake_rows/id')): continue   # ciphertext laid in the printed way
            grid = [None] * n
            for j, cell in enumerate(b): grid[cell] = s[j]
            for an, a in routes.items():
                p = ''.join(grid[cell] for cell in a)
                res.append((score(p), f'{R}x{C} write {bn} read {an}'))
    res.sort(reverse=True)
    return res[:top]
if __name__ == '__main__':
    for k, sh in (('1', 9), ('2', 12), ('3', 12)):
        print('Cipher', k, [(round(a, 1), b) for a, b in search(caesar(CT[k], sh))], flush=True)
