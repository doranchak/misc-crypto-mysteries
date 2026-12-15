"""Collect results/*.json into results/summary.json and compute the remaining small numbers."""
import json, os, sys, numpy as np
from math import comb
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import z340lib as z
from pivots import find_pivots
R = os.path.join(z.HERE, '..', 'results')
ld = lambda n: json.load(open(os.path.join(R, n)))
S = {}
# pivots
pv = find_pivots(z.C)
cnt = {l: {s: z.C.count(s) for s in hs} for l, hs in z.HOMS.items()}
def pm(l, mode):
    if mode == 'uniform': return 1 / len(z.HOMS[l])
    c = cnt[l]; n = sum(c.values()); return sum((v / n) ** 2 for v in c.values())
piv = []
for p in pv:
    r, c = p['corner']
    letters = [z.P[x * 17 + y] for x, y in p['arm1']]
    piv.append(dict(corner_rc=[r + 1, c + 1], pos=r * 17 + c + 1, symbols=p['tri'], corner_symbol=z.C[r * 17 + c], letters=''.join(letters),
                    corner_letter=z.P[r * 17 + c],
                    cells_h=[[x + 1, y + 1] for x, y in p['arm1']], cells_v=[[x + 1, y + 1] for x, y in p['arm2']],
                    pt_h=[z.PT_INDEX[x * 17 + y] + 1 for x, y in p['arm1']], pt_v=[z.PT_INDEX[x * 17 + y] + 1 for x, y in p['arm2']],
                    pt_corner=z.PT_INDEX[r * 17 + c] + 1,
                    p_uniform=float(np.prod([pm(l, 'uniform') for l in letters])), p_usage=float(np.prod([pm(l, 'usage') for l in letters]))))
S['pivots'] = dict(list=piv, letter_level_pivots=len(find_pivots(z.P)),
                   p_both_uniform=piv[0]['p_uniform'] * piv[1]['p_uniform'], p_both_usage=piv[0]['p_usage'] * piv[1]['p_usage'],
                   patterns=ld('patterns.json'))
# + on primes hypergeometric
K, N, n = 68, 340, 24
S['plus_primes'] = dict(p_le1=sum(comb(K, k) * comb(N - K, n - k) for k in (0, 1)) / comb(N, n),
                        positions=[i + 1 for i, s in enumerate(z.C) if s == '+'])
for f in ('coselect.json', 'rowwindow.json', 'cycles_orders.json', 'regions.json', 'regions_uncond.json', 'policies.json', 'ptgrams.json',
          'periodic.json', 'choice_model.json', 'choice_calib.json', 'choice_rotscan.json', 'choice_seams.json', 'choice_window.json',
          'choice_sections.json', 'choice_order_calib2.json', 'battery.json', 'context.json', 'cycle_search.json', 'drop_row_cycles.json', 'model_params.json'):
    S[f[:-5]] = ld(f)
# model-sim evenness
import fingerprint as fp
M = np.load(os.path.join(R, 'model_sims.npy'))[:500]
from nulls import SYMS
ev = [fp.evenness([SYMS[i] for i in row]) for row in M]
S['evenness'] = dict(z340=fp.evenness(z.C), model_mean=float(np.mean(ev)), model_sd=float(np.std(ev)), df=42)
json.dump(S, open(os.path.join(R, 'summary.json'), 'w'), indent=1, default=float)
print('pivots', [(p['letters'], p['corner_letter'], round(1 / p['p_uniform']), round(1 / p['p_usage'])) for p in piv],
      round(1 / S['pivots']['p_both_uniform']), round(1 / S['pivots']['p_both_usage']))
print('+ primes p', S['plus_primes']['p_le1'], 'evenness', S['evenness'])
