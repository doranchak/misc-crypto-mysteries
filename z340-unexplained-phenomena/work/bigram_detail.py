import numpy as np, os, sys, json, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import z340lib as z
from nulls import CS, perm_symbols, SYMS
rng = np.random.default_rng(8)
SIM = perm_symbols(rng, 20000)
O = z.PT_ORDER
occ = collections.defaultdict(list)
for j in range(339):
    a, b = O[j], O[j + 1]
    occ[z.P[a] + z.P[b]].append((a, b))
rows = []
for bg, lst in occ.items():
    if len(lst) < 2: continue
    I1 = np.array([u[0] for u in lst for v in lst if u < v]); I2 = np.array([u[1] for u in lst for v in lst if u < v])
    J1 = np.array([v[0] for u in lst for v in lst if u < v]); J2 = np.array([v[1] for u in lst for v in lst if u < v])
    obs = int(((CS[I1] == CS[J1]) & (CS[I2] == CS[J2])).sum())
    s = ((SIM[:, I1] == SIM[:, J1]) & (SIM[:, I2] == SIM[:, J2])).sum(1)
    rows.append((bg, len(lst), obs, float(s.mean()), ' '.join(z.C[a] + z.C[b] for a, b in lst)))
rows.sort(key=lambda r: -(r[2] - r[3]))
for r in rows[:15]: print(r[0], 'n=%d obs=%d exp=%.2f' % r[1:4], r[4])
print('total obs', sum(r[2] for r in rows), 'exp', round(sum(r[3] for r in rows), 2))
# excluding bigrams fully determined (both letters single-homophone)
single = {l for l, h in z.HOMS.items() if len(h) == 1}
print('excluding bigrams of two single-homophone letters:', sum(r[2] for r in rows if not (r[0][0] in single and r[0][1] in single)), round(sum(r[3] for r in rows if not (r[0][0] in single and r[0][1] in single)), 2))
