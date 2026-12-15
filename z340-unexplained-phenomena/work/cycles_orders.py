import numpy as np, os, sys, json, random, itertools
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import z340lib as z
from cyclestats import letter_seqs, stats_from_seqs, null_dist, zs
rng = random.Random(5)
W = 17
def rows_order(rows, rev_in_row=False):
    o = []
    for r in rows:
        cs = range(16, -1, -1) if rev_in_row else range(17)
        o += [r * W + c for c in cs]
    return o
def colmajor(rows):
    return [r * W + c for c in range(17) for r in rows]
def antidiag(rows):
    rows = list(rows); o = []
    for d in range(len(rows) + 16):
        for r in rows:
            c = d - (r - rows[0])
            if 0 <= c < 17: o.append(r * W + c)
    return o
def diag(rows):
    rows = list(rows); o = []
    for d in range(-(len(rows) - 1), 17):
        for r in rows:
            c = d + (r - rows[0])
            if 0 <= c < 17: o.append(r * W + c)
    return o
S1, S2, S3 = range(0, 9), range(9, 18), range(18, 20)
orders = {}
orders['cipher rows (normal reading)'] = rows_order(range(20))
orders['plaintext order (untransposed)'] = z.PT_ORDER
orders['cipher columns'] = colmajor(range(20))
orders['cipher columns, by section'] = colmajor(S1) + colmajor(S2) + colmajor(S3)
orders['anti-diagonals, by section'] = antidiag(S1) + antidiag(S2) + antidiag(S3)
orders['diagonals, by section'] = diag(S1) + diag(S2) + diag(S3)
orders['boustrophedon rows'] = sum([rows_order([r], r % 2 == 1) for r in range(20)], [])
orders['rows right-to-left'] = rows_order(range(20), True)
orders['top/bottom interleave (1,20,2,19,...)'] = sum([rows_order([r]) for r in itertools.chain.from_iterable(zip(range(10), range(19, 9, -1)))], [])
orders['triangle grid rows (row r starts at col 2r)'] = sum([[ (r) * W + (c + 2 * (r % 9)) % 17 for c in range(17)] for r in range(18)], []) + rows_order(S3)
for perm in itertools.permutations([1, 2, 3]):
    secs = {1: S1, 2: S2, 3: S3}
    orders[f'cipher rows, sections {perm}'] = sum([rows_order(secs[s]) for s in perm], [])
for sh in range(20):
    orders[f'cipher rows starting at row {sh + 1} (wrap)'] = rows_order([(r + sh) % 20 for r in range(20)])
pt_by_sec = {1: z.PT_ORDER[:153], 2: z.PT_ORDER[153:306], 3: z.PT_ORDER[306:]}
for perm in itertools.permutations([1, 2, 3]):
    orders[f'plaintext order, sections {perm}'] = sum([pt_by_sec[s] for s in perm], [])
for k in list(orders):
    if 'wrap' in k or 'sections' in k: continue
    orders[k + ' [reversed]'] = orders[k][::-1]
for k, o in orders.items(): assert sorted(o) == list(range(340)), k
HOMS = {l: hs for l, hs in z.HOMS.items()}
null = null_dist(z.C, z.P, HOMS, rng, n=3000)
res = {'null_mean': {k: float(v.mean()) for k, v in null.items()}, 'null_sd': {k: float(v.std()) for k, v in null.items()}, 'orders': {}}
for name, o in orders.items():
    ob = stats_from_seqs(letter_seqs(z.C, z.P, o), HOMS)
    res['orders'][name] = dict(obs=ob, z=zs(ob, null), p_lru=float((null['lru'] >= ob['lru']).mean()), p_p2c=float((null['p2c'] >= ob['p2c']).mean()))
# Z408 baseline
H408 = {}
for s, l in z.KEY408.items(): H408.setdefault(l, []).append(s)
o408 = list(range(390))
null408 = null_dist(z.Z408[:390], z.Z408P[:390], H408, rng, n=3000)
ob = stats_from_seqs(letter_seqs(z.Z408[:390], z.Z408P[:390], o408), H408)
res['z408'] = dict(obs=ob, z=zs(ob, null408), null_mean={k: float(v.mean()) for k, v in null408.items()})
for part, rng_ in (('Z408 part1 rows1-8', range(0, 136)), ('Z408 part2 rows9-16', range(136, 272)), ('Z408 part3 rows17-23', range(272, 390))):
    sub = list(rng_)
    # null for subset
    nl = null_dist([z.Z408[i] for i in sub], [z.Z408P[i] for i in sub], H408, rng, n=1000)
    ob = stats_from_seqs(letter_seqs([z.Z408[i] for i in sub], [z.Z408P[i] for i in sub], list(range(len(sub)))), H408)
    res[part] = dict(obs=ob, z=zs(ob, nl))
json.dump(res, open(os.path.join(z.HERE, '..', 'results', 'cycles_orders.json'), 'w'), indent=1)
print('null means', {k: round(v, 3) for k, v in res['null_mean'].items()})
print('Z408', res['z408'])
for p in ('Z408 part1 rows1-8', 'Z408 part2 rows9-16', 'Z408 part3 rows17-23'): print(p, res[p])
for name, v in sorted(res['orders'].items(), key=lambda kv: -kv[1]['z']['lru']):
    print(f"{name:52s} lru={v['obs']['lru']:.3f} z={v['z']['lru']:6.2f}  rot z={v['z']['rot']:6.2f}  p2c={v['obs']['p2c']:3d} z={v['z']['p2c']:6.2f}  alt z={v['z']['alt']:6.2f} rep z={v['z']['rep']:6.2f}")
