"""Aggregate z18scan output (RUN_DIR/out/*.tsv) into results/corpus.json and ../data/corpus_hits.tsv"""
import sys, os, json, glob, collections
HERE = os.path.dirname(os.path.abspath(__file__))
out_dir = sys.argv[1]
tot = collections.Counter(); hist = [0] * 19; hits = []
for f in sorted(glob.glob(os.path.join(out_dir, '*.tsv'))):
    for line in open(f, encoding='utf-8', errors='replace'):
        p = line.rstrip('\n').split('\t')
        if p[0] == 'S':
            tot['windows'] += int(p[2]); tot['endwin'] += int(p[3]); tot['PS'] += int(p[4]); tot['PH'] += int(p[5]); tot['PS_end'] += int(p[6])
            for k, v in enumerate(p[7].split(',')): hist[k] += int(v)
        elif p[0] in 'KAPF':
            hits.append(p)
PUBLIC = ('gutenberg', 'wikipedia', 'bible', 'poetry')
others = sorted({h[3] for h in hits if h[0] == 'K' and int(h[4]) > 0})
best = min(int(h[4]) for h in hits if h[0] == 'K' and int(h[4]) > 0)
kex = sorted({h[3] for h in hits if h[0] == 'K' and int(h[4]) == best and h[1] in PUBLIC})
pex = sorted({h[3] for h in hits if h[0] == 'P' and h[1] in PUBLIC})
near = len({h[3] for h in hits if h[0] == 'A' and int(h[6]) == 1})
exact_other = len({h[3] for h in hits if h[0] == 'A' and int(h[6]) == 0 and int(h[4]) > 0})
res = dict(tot); res.update({'hamhist': hist, 'best_ham_other': best, 'best_ham_other_n': hist[best],
           'K_examples': kex, 'P_examples': pex, 'A_near': near, 'A_exact_other': exact_other,
           'F_n': sum(1 for h in hits if h[0] == 'F'), 'F_best': min(int(h[4]) for h in hits if h[0] == 'F' and int(h[4]) > 0)})
json.dump(res, open(os.path.join(HERE, 'results', 'corpus.json'), 'w'))
with open(os.path.join(HERE, '..', 'data', 'corpus_hits.tsv'), 'w') as f:
    f.write('type\tsource\tdocument\twindow\thamming\tends_at_word\tanagram_dist\tisomorph_simple\tisomorph_homophonic\tafter_AFTERLIFE\n')
    for h in hits:
        if h[0] == 'F' and int(h[4]) > 12: continue   # keep the AFTERLIFE continuations that come closest only
        f.write('\t'.join(h) + '\n')
print({k: v for k, v in res.items() if k not in ('K_examples', 'P_examples')}); print(kex); print(pex)
