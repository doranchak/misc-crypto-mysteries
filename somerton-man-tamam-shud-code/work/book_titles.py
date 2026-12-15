"""Look up Gutenberg titles for the books in the best near-matches (../results/scan_matches.tsv).
Usage: python book_titles.py <shard-dir>  (venv python) -> ../results/scan_best.json (deduplicated best matches)"""
import sys, os, glob, re, json
import pyarrow.parquet as pq, pyarrow.compute as pc
H = os.path.dirname(os.path.abspath(__file__)); R = os.path.join(H, '..', 'results')
best = {'L1': 1, 'L3': 2, 'L4': 2, 'L4noO': 2, 'L5': 2, 'L1W': 1, 'L1M': 2}
rows = [l.rstrip('\n').split('\t') for l in open(os.path.join(R, 'scan_matches.tsv'))][1:]
keep = [r for r in rows if r[0] in best and int(r[1]) <= best[r[0]]]
ids = {r[2] for r in keep}
titles = {}
for fn in sorted(glob.glob(os.path.join(sys.argv[1], '*.parquet'))):
    t = pq.read_table(fn, columns=['id'])
    hit = [i for i, x in enumerate(t.column('id').to_pylist()) if x in ids]
    if not hit: continue
    tt = pq.read_table(fn, columns=['id', 'text'])
    for i in hit:
        bid = tt.column('id')[i].as_py(); txt = tt.column('text')[i].as_py()[:600]
        m = re.search(r'(?:EBook|eBook|Ebook) of ([^\n]+?)(?:,? by ([^\n]+))?\n', txt) or re.search(r'Title: ([^\n]+)', txt)
        a = re.search(r'Author: ([^\n]+)', tt.column('text')[i].as_py()[:3000])
        titles[bid] = dict(title=(m.group(1).strip() if m else '?'), author=(a.group(1).strip() if a else (m.group(2) if m and m.lastindex and m.lastindex > 1 and m.group(2) else '?')))
seen, out = set(), []
for r in keep:
    key = (r[0], r[6][:60].lower())
    if key in seen: continue
    seen.add(key)
    out.append(dict(line=r[0], mismatches=int(r[1]), book=r[2], line_start=r[4] == '1', initials=r[5], snippet=r[6][:160],
                    **titles.get(r[2], {})))
json.dump(out, open(os.path.join(R, 'scan_best.json'), 'w'), indent=1)
for o in out: print(o['line'], o['mismatches'], o['book'], o.get('title', '?')[:50], '|', o.get('author', '?')[:30])
