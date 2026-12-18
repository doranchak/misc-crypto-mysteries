"""Summarise -cribdrag runs: per job, the colossus blended score, the recomputed quadgram
score, how many of the seven surnames appear exactly in the decrypt, and the exact-letter
crib-drag score (mean over names of the best fraction of matching letters at any offset).
Prints scores only (no plaintext). usage: cribsumm.py results/colossus_crib*.tsv"""
import csv, sys, re, collections
NAMES = "FARADAY JENSEN FERRIN MAGEAU HARTNELL SHEPARD STINE".split()

def drag(pt):
    tot = 0.
    for w in NAMES:
        L = len(w); best = 0.
        for o in range(len(pt) - L + 1):
            m = sum(a == b for a, b in zip(pt[o:o + L], w)) / L
            best = max(best, m)
        tot += best
    return tot / len(NAMES)

rows = []
for f in sys.argv[1:]:
    rows += list(csv.DictReader(open(f), delimiter='\t'))
by = collections.defaultdict(list)
for r in rows:
    m = re.match(r'(cd[a-z0-9]+)_((?:ct|null)[0-9a-z_]*?)(?:_K(\d+))?$', r['id'])
    fam, inp = m.group(1), m.group(2)
    pt = r['plaintext']
    hits = [w for w in NAMES if w in pt]
    by[fam].append((inp, m.group(3), float(r['score']) if r['score'] else float('nan'),
                    float(r['qscore']) if r['qscore'] else float('nan'), len(hits), drag(pt), hits, r['fields']))
for fam, L in by.items():
    print(f"== {fam}")
    best = {}
    for inp, K, sc, q, nh, dr, hits, fields in L:
        k = inp
        if k not in best or sc > best[k][0]:
            best[k] = (sc, q, nh, dr, K, hits, fields)
    maxn = collections.Counter()
    for inp, K, sc, q, nh, dr, hits, fields in L:
        maxn[inp] = max(maxn[inp], nh)
    for k, (sc, q, nh, dr, K, hits, fields) in sorted(best.items()):
        print(f"  {k:10} best blended {sc:8.3f}  q {q:7.3f}  names exact {nh}/7  drag {dr:.3f}  "
              f"K={K or '-'}  {','.join(hits)}  [{fields[:40]}]  max names any job {maxn[k]}")
    real = [v for k, v in best.items() if not k.startswith('null')]
    nul = [v for k, v in best.items() if k.startswith('null')]
    if real and nul:
        print(f"  margin blended {max(v[0] for v in real) - max(v[0] for v in nul):+.3f}  "
              f"q {max(v[1] for v in real) - max(v[1] for v in nul):+.3f}  "
              f"names {max(v[2] for v in real)} vs {max(v[2] for v in nul)}")
