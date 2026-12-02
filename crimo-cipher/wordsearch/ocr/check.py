"""Check consensus grids against word lists; list A/B disagreements and
words not found."""
import pickle, sys
from validate import load_lists, find
from extract import SCRATCH

C = pickle.load(open(SCRATCH + '/consensus.pkl', 'rb'))
lists = load_lists()
tot_dis = 0
for pz in sorted(C):
    d = C[pz]
    A = [''.join(r) for r in d['A']]; B = [''.join(r) for r in d['B']]
    dis = [(r, c, d['A'][r][c], d['B'][r][c]) for r in range(d['R']) for c in range(d['K']) if d['A'][r][c] != d['B'][r][c]]
    tot_dis += len(dis)
    nfA, nfB = [], []
    for w in lists[pz]['A']:
        for rows, nf in ((A, nfA), (B, nfB)):
            ex, best = find(rows, w)
            if not ex:
                ex2, best2 = find(rows, w.replace('-', ''))
                if not ex2:
                    nf.append((w, best[0], best[1], [(best[2][i], w[i]) for i in best[3]]))
    print('P%d %dx%d dis=%d notfoundA=%d notfoundB=%d' % (pz, d['R'], d['K'], len(dis), len(nfA), len(nfB)))
    if dis: print('   dis', dis)
    for x in nfA: print('   A-miss', x)
    for x in nfB: print('   B-miss', x)
print('total disagreements', tot_dis)
