"""Aggregate all colossus result TSVs into one row per solver family and length:
best recomputed quadgram score (mean log10) on the real inputs vs on the shuffled nulls.
usage: report_table.py results/colossus_*.tsv"""
import csv, sys, re, collections
GROUP = [(r'^railv?$', 'railfence'), (r'^routev?$', 'route'), (r'^tpo$', 'transperoffset'),
         (r'^tmx$', 'transmatrix'), (r'^pcol$', 'pcol'), (r'^st$', 'st'), (r'^tcl$', 'transcol-l'),
         (r'^rcol$', 'routecol'), (r'^tile\dx\d$', 'tile (2-100 cols)'), (r'^tsq\dx\d$', 'tile (10-26 cols)'),
         (r'^amsco$', 'amsco'), (r'^mysz$', 'myszkowski'), (r'^rede$', 'redefence'),
         (r'^perm$', 'transposition'), (r'^swag$', 'swagman'), (r'^tc$', 'transcol'),
         (r'^dc$', 'transcol2-dc'), (r'^pm$', 'pairmerge'), (r'^dcw$', 'transcol2-dc wide'),
         (r'^t2$', 'transcol2'),
         (r'^cdtc$', 'crib transcol'), (r'^cdmysz$', 'crib myszkowski'), (r'^cdamsco$', 'crib amsco'),
         (r'^cdt2$', 'crib transcol2')]
best = collections.defaultdict(dict)
for f in sys.argv[1:]:
    for r in csv.DictReader(open(f), delimiter='\t'):
        m = re.match(r'([a-z0-9]+?)_((?:ct|null|grid|gridnull)[0-9a-z_]*?)(?:_([KW]\d+|\d+-\d+))?$', r['id'])
        if not m: continue
        fam = next((g for p, g in GROUP if re.match(p, m.group(1))), None)
        if fam is None: continue
        inp = m.group(2)
        n = '260' if '260' in inp else '286'
        kind = 'null' if inp.startswith(('null', 'gridnull')) else 'real'
        # pairmerge reports a total 6-gram+spaces score; crib runs report a blended score
        val = float(r['score']) if fam == 'pairmerge' else (float(r['qscore']) if r['qscore'] else None)
        if val is None: continue
        k = (fam, n, kind)
        if k not in best or val > best[k][0]:
            best[k] = (val, inp, r['fields'][:50])
fams = []
for (fam, n, kind) in best:
    if (fam, n) not in fams: fams.append((fam, n))
for fam, n in fams:
    rr = best.get((fam, n, 'real')); nn = best.get((fam, n, 'null'))
    print(f"{fam:20} {n}  real {rr[0]:9.3f} ({rr[1]:9})  null {nn[0] if nn else float('nan'):9.3f}  "
          f"margin {rr[0] - (nn[0] if nn else float('nan')):+.3f}   [{rr[2]}]")
