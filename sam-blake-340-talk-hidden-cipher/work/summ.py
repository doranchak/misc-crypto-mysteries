"""Summarize a results TSV: per job family, the recomputed quadgram score on each input."""
import csv, collections, sys, re
for f in sys.argv[1:]:
    rows = list(csv.DictReader(open(f), delimiter='\t'))
    by = collections.defaultdict(dict)
    for r in rows:
        m = re.match(r'(.*?)_((?:ct|null|grid|gridnull)[0-9a-z_]*?)(?:_([KW]\d+))?$', r['id'])
        fam = m.group(1) + ('' if not m.group(3) else '')
        inp = m.group(2)
        q = float(r['qscore']) if r['qscore'] else float('nan')
        key = r['fields']
        if inp not in by[fam] or q > by[fam][inp][0]:
            by[fam][inp] = (q, key[:40], r['time_s'])
    for fam, d in by.items():
        for n in ('286', '260'):
            real = {k: v for k, v in d.items() if not k.startswith(('null', 'gridnull')) and n in k}
            nul = {k: v for k, v in d.items() if k.startswith(('null', 'gridnull')) and n in k}
            if not real: continue
            mr = max(v[0] for v in real.values()); mn = max(v[0] for v in nul.values()) if nul else float('nan')
            print(f"{fam:10} {n} REAL " + " ".join(f"{k}:{v[0]:.3f}" for k, v in real.items()) +
                  " | NULL " + " ".join(f"{v[0]:.3f}" for k, v in nul.items()) + f" | margin {mr-mn:+.3f}")
