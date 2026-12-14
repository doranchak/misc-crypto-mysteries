"""Assemble results/terms.json + results/terms.csv from the C runs (results/regions_equal_1_130.txt etc.),
the JS polygon counts (results/polygons_equal.json) and the OEIS b-files; print the checks used in the report.

C output columns: n regions V E crossing_pairs interior_points multi_points deficit m3:.. m4:..
"""
import json, os, csv
from math import gcd, comb

HERE = os.path.dirname(os.path.abspath(__file__))
R = os.path.join(HERE, '..', 'results')


def read_c(fn):
    out = {}
    for line in open(os.path.join(R, fn)):
        p = line.split()
        if not p:
            continue
        n = int(p[0])
        mult = {int(t.split(':')[0][1:]): int(t.split(':')[1]) for t in p[8:]}
        out[n] = dict(n=n, regions=int(p[1]), V=int(p[2]), E=int(p[3]), crossings=int(p[4]),
                      interior=int(p[5]), multi=int(p[6]), deficit=int(p[7]), mult=mult)
    return out


def bfile(name):
    d = {}
    for line in open(os.path.join(R, name)):
        p = line.split()
        if len(p) == 2 and p[0].isdigit():
            d[int(p[0])] = int(p[1])
    return d


def isprime(n):
    return n > 1 and all(n % q for q in range(2, int(n ** 0.5) + 1))


eq = read_c('regions_equal_1_130.txt')
harm = read_c('regions_harmonic_1_60.txt')
gen = read_c('regions_generic_1_40.txt')
polys = json.load(open(os.path.join(R, 'polygons_equal.json')))
bA, bV, bE, bH = bfile('b332953.txt'), bfile('b333026.txt'), bfile('b333027.txt'), bfile('b332358.txt')

checks = {}
checks['A332953_match'] = all(eq[n]['regions'] == bA[n] for n in bA if n in eq)
checks['A333026_match'] = all(eq[n]['V'] == bV[n] for n in bV if n in eq)
checks['A333027_match'] = all(eq[n]['E'] == bE[n] for n in bE if n in eq)
checks['A333025_match_n_le_40'] = all(v['matchA333025'] for v in polys.values())
checks['oeis_terms_checked'] = max(bA)
checks['A332358_match'] = all(harm[n]['regions'] == bH[n] for n in bH if n in harm)
checks['harmonic_formula'] = all(
    harm[n]['regions'] == n * n + sum((n - i) * (n - j) for i in range(1, n) for j in range(1, n) if gcd(i, j) == 1)
    for n in harm)
checks['generic_formula'] = all(gen[n]['regions'] == n * n + comb(n, 2) ** 2 and gen[n]['multi'] == 0 for n in gen)
checks['region_identity'] = all(
    eq[n]['regions'] == n * n + sum((m - 1) * k for m, k in eq[n]['mult'].items()) + eq[n]['interior'] - sum(eq[n]['mult'].values())
    for n in eq)
checks['crossings_C(n,2)^2'] = all(eq[n]['crossings'] == comb(n, 2) ** 2 for n in eq)
# prime step: D(p) = D(p-1), i.e. a(p) = a(p-1) + (p-1)^3 + 2p - 1
checks['prime_step'] = all(eq[p]['deficit'] == eq[p - 1]['deficit'] and
                           eq[p]['regions'] == eq[p - 1]['regions'] + (p - 1) ** 3 + 2 * p - 1
                           for p in eq if isprime(p) and p - 1 in eq)
checks['composite_increases_n_ge_6'] = all(eq[n]['deficit'] > eq[n - 1]['deficit']
                                           for n in eq if n >= 6 and not isprime(n))
checks['n10'] = eq[10]
for k, v in checks.items():
    print(k, v)

rows = []
for n in sorted(eq):
    e = eq[n]
    g = n * n + comb(n, 2) ** 2
    row = dict(n=n, a=e['regions'], generic=g, deficit=e['deficit'], V=e['V'], E=e['E'],
               crossings=e['crossings'], interior=e['interior'], multi=e['multi'], mult=e['mult'],
               polys=polys.get(str(n), {}).get('polys'), oeis=(bA.get(n) == e['regions']) if n in bA else None,
               harmonic=harm[n]['regions'] if n in harm else None, prime=isprime(n))
    rows.append(row)
json.dump(dict(rows=rows, checks={k: v for k, v in checks.items() if k != 'n10'}), open(os.path.join(R, 'terms.json'), 'w'))
with open(os.path.join(R, 'terms.csv'), 'w', newline='') as f:
    w = csv.writer(f)
    w.writerow(['n', 'regions_a(n)', 'generic_n2+C(n,2)^2', 'deficit', 'vertices', 'edges', 'crossing_pairs',
                'interior_points', 'points_m>=3', 'multiplicities', 'kgon_counts_k=3..', 'in_OEIS_bfile'])
    for r in rows:
        w.writerow([r['n'], r['a'], r['generic'], r['deficit'], r['V'], r['E'], r['crossings'], r['interior'],
                    r['multi'], ' '.join(f'm{m}:{k}' for m, k in sorted(r['mult'].items())),
                    ' '.join(map(str, r['polys'])) if r['polys'] else '', r['oeis']])
print('new terms beyond the OEIS b-file:', [r['n'] for r in rows if r['oeis'] is None][:3], '...', rows[-1]['n'])
for n in (40, 70, 100, 130):
    if n in eq:
        print(n, 'D/n^4 = %.5f' % (eq[n]['deficit'] / n ** 4), 'a/generic = %.5f' % (eq[n]['regions'] / (n * n + comb(n, 2) ** 2)))
