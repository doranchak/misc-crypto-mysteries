"""Is the avoidance tied to grid rows or to a sliding window in some writing order?"""
import numpy as np, os, sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import z340lib as z
from nulls import CS, PL, perm_symbols
rng = np.random.default_rng(2)
SIM = perm_symbols(rng, 20000)
R = np.arange(340) // 17; Cc = np.arange(340) % 17
PTI = np.array(z.PT_INDEX)
def st(pairs):
    i = np.array([a for a, b in pairs]); j = np.array([b for a, b in pairs])
    obs = int((CS[i] == CS[j]).sum()); s = (SIM[:, i] == SIM[:, j]).sum(1)
    return dict(n=len(pairs), obs=obs, exp=round(float(s.mean()), 2), z=round(float((obs - s.mean()) / s.std()), 2), p_lo=float((s <= obs).mean()))
same = [(a, b) for a in range(340) for b in range(a + 1, 340) if PL[a] == PL[b]]
out = {}
out['same row (cipher grid)'] = st([(a, b) for a, b in same if R[a] == R[b]])
out['linear dist<=16, crossing a row break'] = st([(a, b) for a, b in same if b - a <= 16 and R[a] != R[b]])
out['adjacent rows, same col or any'] = st([(a, b) for a, b in same if R[b] - R[a] == 1])
out['rows 2 apart'] = st([(a, b) for a, b in same if R[b] - R[a] == 2])
out['rows 3-5 apart'] = st([(a, b) for a, b in same if 3 <= R[b] - R[a] <= 5])
out['rows >=6 apart'] = st([(a, b) for a, b in same if R[b] - R[a] >= 6])
# untransposed (plaintext) grid rows of 17
out['same row of untransposed grid'] = st([(a, b) for a, b in same if PTI[a] // 17 == PTI[b] // 17])
out['same row of untransposed grid, not same cipher row'] = st([(a, b) for a, b in same if PTI[a] // 17 == PTI[b] // 17 and R[a] != R[b]])
# per section
for s, rows in (('sec1', range(0, 9)), ('sec2', range(9, 18)), ('sec3', range(18, 20))):
    out[f'same row, {s}'] = st([(a, b) for a, b in same if R[a] == R[b] and R[a] in rows])
# per row
out['per_row'] = {}
for r in range(20):
    pr = [(a, b) for a, b in same if R[a] == R[b] == r]
    out['per_row'][r + 1] = st(pr) if pr else None
for k, v in out.items():
    if k != 'per_row': print(f'{k:50s}', v)
print('per row obs/exp:', ' '.join(f"{r}:{v['obs']}/{v['exp']}" for r, v in out['per_row'].items() if v))
json.dump(out, open(os.path.join(z.HERE, '..', 'results', 'rowwindow.json'), 'w'), indent=1)
