"""Find 'pivots': a trigram that reads the same along two perpendicular arms meeting at a corner.
Shape (orientation o): corner X; arm1 = 3 cells approaching X along direction a; arm2 = 3 cells approaching X along b."""
import sys, json, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import z340lib as z
W, H = 17, 20
DIRS = [(1, 0), (-1, 0), (0, 1), (0, -1)]

def find_pivots(C, rows=H, cols=W, armlen=3):
    out = []
    for r in range(rows):
        for c in range(cols):
            for a in DIRS:
                for b in DIRS:
                    if a[0] * b[0] + a[1] * b[1] != 0 or a >= b: continue  # perpendicular, unordered
                    arm1 = [(r - a[0] * i, c - a[1] * i) for i in range(armlen, 0, -1)]
                    arm2 = [(r - b[0] * i, c - b[1] * i) for i in range(armlen, 0, -1)]
                    if not all(0 <= x < rows and 0 <= y < cols for x, y in arm1 + arm2): continue
                    s1 = tuple(C[x * cols + y] for x, y in arm1)
                    s2 = tuple(C[x * cols + y] for x, y in arm2)
                    if s1 == s2:
                        out.append(dict(corner=(r, c), a=a, b=b, arm1=arm1, arm2=arm2, tri=''.join(map(str, s1))))
    return out

if __name__ == '__main__':
    pv = find_pivots(z.C)
    for p in pv:
        r, c = p['corner']
        print('corner', (r + 1, c + 1), 'pos', r * 17 + c + 1, 'dirs', p['a'], p['b'], 'tri', p['tri'], 'corner sym', z.C[r * 17 + c],
              'letters', ''.join(z.P[x * 17 + y] for x, y in p['arm1']), ''.join(z.P[x * 17 + y] for x, y in p['arm2']), z.P[r * 17 + c],
              'pt idx arm1', [z.PT_INDEX[x * 17 + y] for x, y in p['arm1']], 'arm2', [z.PT_INDEX[x * 17 + y] for x, y in p['arm2']], 'corner', z.PT_INDEX[r * 17 + c])
