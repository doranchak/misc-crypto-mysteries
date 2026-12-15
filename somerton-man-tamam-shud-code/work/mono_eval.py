"""Evaluate monosa output (../results/mono_sa_raw.tsv, same order as ../results/mono_inputs.json).
Writes ../results/mono_sa.json (scores only; candidate plaintexts kept in mono_sa_raw.tsv).
Usage: python mono_eval.py <5gram.bin>   (the gunzipped AZdecrypt 5-gram table, 26^5 bytes)"""
import json, os, numpy as np
H = os.path.dirname(os.path.abspath(__file__)); R = os.path.join(H, '..', 'results')
items = json.load(open(os.path.join(R, 'mono_inputs.json')))
rows = [l.rstrip('\n').split('\t') for l in open(os.path.join(R, 'mono_sa_raw.tsv'))]
import gzip, sys
res = {'code': {}, 'planted': [], 'planted_initials': [], 'null_perm': []}
NG = np.fromfile(sys.argv[1], dtype=np.uint8)
def sc(s):
    v = [ord(c) - 65 for c in s]
    return float(np.mean([NG[(((v[i]*26+v[i+1])*26+v[i+2])*26+v[i+3])*26+v[i+4]] for i in range(len(v)-4)]))
for it, (s, key, pt) in zip(items, rows):
    s = float(s)
    if it['kind'] == 'code': res['code'][it['variant']] = s
    elif it['kind'].startswith('planted'):
        acc = np.mean([a == b for a, b in zip(pt, it['pt'])])
        res[it['kind']].append(dict(score=s, true_score=sc(it['pt']), char_acc=float(acc)))
    else: res['null_perm'].append(s)
summ = dict(code=res['code'])
for k in ['planted', 'planted_initials']:
    a = res[k]
    summ[k] = dict(n=len(a), mean_score=float(np.mean([x['score'] for x in a])), mean_true_score=float(np.mean([x['true_score'] for x in a])),
                   frac_solved=float(np.mean([x['char_acc'] > 0.9 for x in a])), mean_char_acc=float(np.mean([x['char_acc'] for x in a])),
                   frac_found_ge_true=float(np.mean([x['score'] >= x['true_score'] - 0.01 for x in a])))
nl = np.array(res['null_perm'])
summ['null_perm'] = dict(n=len(nl), mean=float(nl.mean()), max=float(nl.max()), p95=float(np.percentile(nl, 95)))
summ['code_percentile_vs_null'] = {v: float((nl < s).mean() * 100) for v, s in res['code'].items()}
json.dump(summ, open(os.path.join(R, 'mono_sa.json'), 'w'), indent=1)
print(json.dumps(summ, indent=1))
