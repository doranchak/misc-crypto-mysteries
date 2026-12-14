"""Re-map solver input with same-shape variants merged (quadrilaterals, C-with-inner-dots, dash-dot-below,
triangles, reversed-C with/without dot).  Usage: python -I merge_variants.py codes.json in.txt out.txt out_codes.json"""
import json, sys
c = json.load(open(sys.argv[1])); codes = c['codes']
MERGE = {'Ho': 'Hd', 'Hp': 'Hd', 'G2': 'Gi', 'Ct': 'Cd', 'Iq': 'It', 'O0': 'Oo'}
new = sorted({MERGE.get(x, x) for x in codes}); nid = {x: i for i, x in enumerate(new)}
n, K = map(int, open(sys.argv[2]).readline().split()); s = list(map(int, open(sys.argv[2]).read().split()[2:]))
s2 = [-1 if v < 0 else nid[MERGE.get(codes[v], codes[v])] for v in s]
open(sys.argv[3], 'w').write('%d %d\n%s\n' % (len(s2), len(new), ' '.join(map(str, s2))))
truth = {MERGE.get(k, k): v for k, v in c['truth'].items()}
json.dump(dict(codes=new, truth=truth, words=[[MERGE.get(x, x) for x in w] for w in c['words']]), open(sys.argv[4], 'w'), indent=1)
print(len(new), 'symbols')
