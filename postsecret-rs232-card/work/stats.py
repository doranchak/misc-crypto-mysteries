"""Check the April-2021 observations about the card's bit grid against the RS-232 framing.

Usage (from the report folder): /opt/homebrew/bin/python3.11 work/stats.py
"""
import itertools, json, os, re
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
rows = [l.strip() for l in open(os.path.join(ROOT, 'transcription.txt')) if l.strip() and not l.startswith('#')]
out = {}
for gap in '01':
    rs = [r.replace('?', gap) for r in rows]
    inner = [r[3:52] for r in rs]                  # first start bit .. last data bit
    hi = [len(m) for r in inner for m in re.findall('1+', r)]
    lo = [len(m) for r in inner for m in re.findall('0+', r)]
    out[gap] = {'max_high_run': max(hi), 'high_run_hist': {k: hi.count(k) for k in sorted(set(hi))},
                'max_low_run_inside': max(lo), 'low_run_hist': {k: lo.count(k) for k in sorted(set(lo))}}
    cols = {c: ''.join(r[c] for r in rs) for c in range(56)}
    out[gap]['all_low_columns'] = [c for c in range(56) if set(cols[c]) == {'0'}]
    out[gap]['all_high_columns'] = [c for c in range(56) if set(cols[c]) == {'1'}]
print(json.dumps(out, indent=1))
json.dump(out, open(os.path.join(ROOT, 'results', 'stats.json'), 'w'), indent=1)
