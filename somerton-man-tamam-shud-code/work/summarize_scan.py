"""Aggregate initscan outputs.  Usage: python3 summarize_scan.py <scan-dir>
Writes ../results/scan_summary.json (histograms, totals, planted-control check, permutation-control comparison)
and ../results/scan_matches.tsv (all reported near-matches with their source text snippet)."""
import sys, os, glob, json, collections
import numpy as np
H = os.path.dirname(os.path.abspath(__file__)); R = os.path.join(H, '..', 'results')
hist = collections.defaultdict(lambda: collections.Counter())
tot = dict(words=0, books=0, init=[0] * 26, lineinit=[0] * 26, letters=[0] * 26)
matches = []
for fn in sorted(glob.glob(os.path.join(sys.argv[1], 'scan_*.tsv'))):
    for line in open(fn, encoding='utf-8', errors='replace'):
        p = line.rstrip('\n').split('\t')
        if p[0] == 'H':
            hist[p[1]][int(p[2])] += int(p[3])
        elif p[0] == 'M':
            matches.append(p[1:])
        elif p[0] == 'S':
            tot['words'] += int(p[2]); tot['books'] += int(p[4])
            for key, field in (('init', p[5]), ('lineinit', p[6]), ('letters', p[7])):
                v = [int(x) for x in field.split()[1:]]
                tot[key] = [a + b for a, b in zip(tot[key], v)]
planted = json.load(open(os.path.join(R, 'planted.json')))
pc = []
for pdef in planted:
    hits = [m for m in matches if m[0] == pdef['name'] and m[1] == '0']
    pc.append(dict(name=pdef['name'], expected_book=pdef['book'], exact_hits=len(hits),
                   found_in_expected=any(m[2] == pdef['book'] for m in hits)))
cmp = {}
for L in ['L1', 'L3', 'L4', 'L5']:
    real = hist[L]
    perms = [hist[f'{L}_perm{i:02d}'] for i in range(20)]
    ks = sorted(real)
    row = {}
    for k in ks:
        pv = np.array([p[k] for p in perms], float)
        row[k] = dict(real=real[k], perm_mean=float(pv.mean()), perm_min=float(pv.min()), perm_max=float(pv.max()),
                      real_rank=int((pv < real[k]).sum()))
    # minimum mismatch distance achieved
    row['min_k_real'] = min([k for k in ks if real[k] > 0], default=None)
    row['min_k_perms'] = [min([k for k in sorted(p) if p[k] > 0], default=None) for p in perms]
    cmp[L] = row
summary = dict(totals=tot, histograms={k: dict(v) for k, v in hist.items()}, planted=pc, permutation_comparison=cmp,
               n_reported_matches=len(matches))
json.dump(summary, open(os.path.join(R, 'scan_summary.json'), 'w'), indent=1)
with open(os.path.join(R, 'scan_matches.tsv'), 'w') as f:
    f.write('pattern\tmismatches\tbook\tword_index\tline_start\tinitials\tsnippet\n')
    for m in sorted(matches, key=lambda m: (m[0], int(m[1]))):
        if m[0].startswith('PLANT'): continue
        f.write('\t'.join([m[0], m[1], m[2], m[3], m[4], m[6], m[5][:300]]) + '\n')
print('books', tot['books'], 'words', tot['words'])
print('planted controls:', [(p['name'], p['exact_hits'], p['found_in_expected']) for p in pc])
for L, row in cmp.items():
    print(L, {k: (v['real'], round(v['perm_mean'], 1)) for k, v in row.items() if isinstance(k, int)}, 'min k real', row['min_k_real'], 'perms', row['min_k_perms'])
for k in ['L1', 'L1W', 'L1M', 'L2x', 'L3', 'L4', 'L4noO', 'L5']:
    print(k, dict(sorted(hist[k].items())))
