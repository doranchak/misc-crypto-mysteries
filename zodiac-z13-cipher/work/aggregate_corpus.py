"""Aggregate z13scan output into distinct phrases with tiers, likelihoods and base rates.
usage: python aggregate_corpus.py SCAN_OUT_DIR OUT_JSON
"""
import sys, os, glob, json, math, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import z13lib as z

out_dir, out_json = sys.argv[1], sys.argv[2]
windows = collections.Counter()
src_tier = collections.defaultdict(collections.Counter)
ph = {}
for fn in glob.glob(os.path.join(out_dir, '*.tsv')):
    for line in open(fn, encoding='utf-8', errors='replace'):
        f = line.rstrip('\n').split('\t')
        if f[0] == 'S':
            windows[f[1]] += int(f[2])
            continue
        if f[0] != 'H' or len(f) < 9:
            continue
        src, doc, phrase = f[1], f[2], f[3]
        e = ph.get(phrase)
        if e is None:
            e = ph[phrase] = dict(n=0, nameis=0, src=collections.Counter(), doc=doc, flags=tuple(int(x) for x in f[4:8]))
        e['n'] += 1
        e['nameis'] += int(f[8])
        e['src'][src] += 1

total = sum(windows.values())
tiers = collections.Counter()      # occurrence-weighted
dtiers = collections.Counter()     # distinct phrases
lsum = dict(mix=0.0, simple=0.0, hom=0.0)
rows = []
for phrase, e in ph.items():
    c = z.classify(phrase)
    sc = z.score(phrase)
    t = c['tier']
    tiers[t] += e['n']
    dtiers[t] += 1
    for src in e['src']:
        src_tier[src][t] += e['src'][src]
    lsum['mix'] += sc['L_mix'] * e['n']
    lsum['simple'] += sc['L_simple'] * e['n']
    lsum['hom'] += sc['L_hom'] * e['n']
    rows.append(dict(p=phrase, tier=t, n=e['n'], nameis=e['nameis'], src=dict(e['src']), doc=e['doc'],
                     es=c['err_simple'], eh=c['err_hom'], Ls=sc['L_simple'], Lh=sc['L_hom'], Lm=sc['L_mix']))

mean = {k: v / total for k, v in lsum.items()}
for r in rows:
    r['lr'] = math.log10(r['Lm'] / mean['mix']) if r['Lm'] > 0 else None
stats = dict(total_windows=total, windows_by_source=dict(windows), tier_occurrences=dict(tiers), tier_distinct=dict(dtiers),
             base_rate={t: tiers[t] / total for t in 'ABCD'},
             base_rate_cumulative={'A': tiers['A'] / total, 'AB': (tiers['A'] + tiers['B']) / total,
                                   'ABC': (tiers['A'] + tiers['B'] + tiers['C']) / total,
                                   'ABCD': sum(tiers[t] for t in 'ABCD') / total},
             mean_L=mean, src_tier={s: dict(v) for s, v in src_tier.items()})
json.dump(dict(stats=stats, rows=rows), open(out_json, 'w'))
print(json.dumps({k: stats[k] for k in ('total_windows', 'tier_occurrences', 'tier_distinct', 'base_rate', 'mean_L')}, indent=1))
