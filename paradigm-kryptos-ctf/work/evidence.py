"""Statistics quoted in the report (period IC, coincidence counts, layer-peeling ICs)."""
import sys, json, collections
sys.path.insert(0, '.')
from kryptos_ctf import *
def ic(s):
    c = collections.Counter(s); n = len(s)
    return sum(v*(v-1) for v in c.values()) / (n*(n-1))
def per_ic(s, p): return sum(ic(s[k::p]) for k in range(p)) / p * 26
def coinc(s, d): return sum(s[i] == s[i+d] for i in range(len(s)-d))
pt, S, chain = solve_all()
out = {}
for i in range(1, 11):
    c = ct(i)
    rows = sorted(((per_ic(c, p), p) for p in range(1, 61) if len(c)//p >= 3), reverse=True)[:5]
    out[f'PK{i}'] = {'len': len(c), 'IC': round(ic(c)*26, 3), 'top_period_IC': [(p, round(v, 2)) for v, p in rows],
                     'plain_IC': round(ic(pt[i])*26, 3)}
# PK4 coincidences at distance 45 vs others
c4 = ct(4); n = len(c4)
out['PK4_coinc45'] = coinc(c4, 45); out['PK4_coinc45_expected'] = round((n-45)/26, 1)
# PK3 coincidences at multiples of 40
c3 = ct(3); out['PK3_coinc40'] = coinc(c3, 40); out['PK3_coinc40_expected'] = round((len(c3)-40)/26, 1)
# Layer peeling ICs
x6 = q3_dec(ct(6), 'PORTAL'); out['PK6_after_PORTAL_IC'] = round(ic(x6)*26, 3)
x4 = q3_dec(q3_dec(ct(4), 'VERDIGRIS'), 'OCHRE'); out['PK4_after_Q_IC'] = round(ic(x4)*26, 3)
x5 = q3_dec(ct(5), pt[4]); out['PK5_after_runkey_IC'] = round(ic(x5)*26, 3)
x7 = hill_dec(ct(7), 'ALCHEMIST'); out['PK7_after_Hill_periodIC6'] = round(per_ic(x7, 6), 3)
x9 = col_dec(ct(9), 'BEAMWORK'); y9 = spiral_dec(x9, 12); out['PK9_after_transpositions_periodIC9'] = round(per_ic(y9, 9), 3)
# PK6 blind alignment: relative KA shifts recovered by column correlation (0,2,24,1,4,14) vs PORTAL
out['PORTAL_relative_shifts'] = [(KA.index(k) - KA.index('P')) % 26 for k in 'PORTAL']
# PK10 chain intermediates
steps = []; s = ct(10)
for t, k in reversed(chain):
    s = DEC[t](s, k); steps.append((t, k if isinstance(k, str) and len(k) < 30 else ('PK4 plaintext' if t == 'Q' else k), round(ic(s)*26, 3), s[:40]))
out['PK10_steps'] = steps
json.dump(out, open('../results/evidence.json', 'w'), indent=1)
for k, v in out.items():
    if k != 'PK10_steps': print(k, v)
for st in steps: print(st)
