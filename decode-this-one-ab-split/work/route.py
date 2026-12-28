"""Exact reading route that reproduces the ciphertext from the reconstructed grid."""
import json
from ct import A, B
C = A + B
sol = json.load(open('../results/solution.json'))
P = sol['plaintext_grid']
route = []
for c in range(4):                       # columns 0-3: rows 0-4, then row 5 of previous column, then row 6
    route += [(r, c) for r in range(5)]
    if c > 0: route.append((5, c - 1))
    route.append((6, c))
route += [(0,4),(1,4),(4,4),(3,4),(2,4),(5,3),(0,5),(5,4),(6,4),(1,5),(2,5),(3,5),(4,5),(5,5),(6,5)]
for c in range(6, 14):                   # right block: clean column reads
    route += [(r, c) for r in range(7) if c < len(P[r])]
assert len(route) == 97 and len(set(route)) == 97
out = ''.join(P[r][c] for r, c in route)
print('route reproduces ciphertext exactly:', out == C)
clean = [(r, c) for c in range(14) for r in range(7) if c < len(P[r])]
anom = [i for i in range(97) if route[i] != clean[i]]
print('ct positions where route differs from a clean column read:', len(anom))
sol['route'] = route; sol['route_exact'] = (out == C)
sol['note_route'] = ("cols 0-3: rows 0-4, row 5 of the previous column, row 6; col 4 rows 2/4 swapped; "
                     "col 5 top space written early; cols 6-13 clean")
json.dump(sol, open('../results/solution.json', 'w'), ensure_ascii=False, indent=1)
