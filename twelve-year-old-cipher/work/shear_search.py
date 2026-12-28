"""Grid shear (row/column 'Caesar' rotations by multiples of index) transposition search."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
def perms(R, C):
    for a in range(R):
        for b in range(C):
            for order in ('cr', 'rc'):
                m = []
                for r in range(R):
                    for c in range(C):
                        if order == 'cr':   # shift column c down by a*c, then row r' right by b*r'
                            r2 = (r + a * c) % R; c2 = (c + b * r2) % C
                        else:
                            c2 = (c + b * r) % C; r2 = (r + a * c2) % R
                        m.append(r2 * C + c2)
                yield f'a={a} b={b} {order}', m
for k, sh in (('1', 9), ('2', 12), ('3', 12)):
    s = caesar(CT[k], sh); n = len(s); W = len(ROWS[k][0]); res = []
    dims = [(n // W, W), (W, n // W)]
    for R, C in dims:
        for name, m in perms(R, C):
            p1 = ''.join(s[m[i]] for i in range(n))       # plaintext cell i went to m[i]
            inv = [0] * n
            for i, j in enumerate(m): inv[j] = i
            p2 = ''.join(s[inv[i]] for i in range(n))
            res.append((score(p1), f'{R}x{C} {name} fwd')); res.append((score(p2), f'{R}x{C} {name} inv'))
    res.sort(reverse=True)
    print('Cipher', k, [(round(a, 1), b) for a, b in res[:5]])
