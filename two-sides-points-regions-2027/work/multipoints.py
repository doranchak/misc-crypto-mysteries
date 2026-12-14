"""List the interior points of the equally spaced figure where >= 3 chords meet (exact Fractions).
Chord S(a,b) joins (a,0) to (0,b) (x/a + y/b = 1).  Usage: python3 multipoints.py N > ../results/multipoints_nN.json
Also prints a summary.  A point (x0,y0) lies on S(a,b) iff (a - x0)(b - y0) = x0*y0 (a hyperbola)."""
import sys, json
from fractions import Fraction as F
from collections import defaultdict

def multipoints(n):
    pts = defaultdict(set)
    ch = [(a, b) for a in range(1, n + 1) for b in range(1, n + 1)]
    for i, (a1, b1) in enumerate(ch):
        for (a2, b2) in ch[i + 1:]:
            if (a1 - a2) * (b1 - b2) >= 0:
                continue
            D = a2 * b1 - a1 * b2
            x = F(a1 * a2 * (b1 - b2), D); y = F(b1 * b2 * (a2 - a1), D)
            pts[(x, y)].update([(a1, b1), (a2, b2)])
    return {p: sorted(s) for p, s in pts.items()}

if __name__ == '__main__':
    n = int(sys.argv[1])
    P = multipoints(n)
    multi = sorted([(p, s) for p, s in P.items() if len(s) >= 3], key=lambda t: (-len(t[1]), t[0][1], t[0][0]))
    out = []
    for (x, y), s in multi:
        assert all((a - x) * (b - y) == x * y for a, b in s)
        out.append({'x': str(x), 'y': str(y), 'm': len(s), 'chords': s, 'hyperbola': f'(a - {x})(b - {y}) = {x*y}'})
    json.dump(out, sys.stdout, indent=0)
    from collections import Counter
    c = Counter(len(s) for s in P.values())
    D = sum((m - 1) * (m - 2) // 2 * k for m, k in c.items())
    regions = n * n + sum((m - 1) * k for m, k in c.items())
    print(f'\n# n={n} interior points={len(P)} by multiplicity={dict(sorted(c.items()))} deficit={D} regions={regions}', file=sys.stderr)
