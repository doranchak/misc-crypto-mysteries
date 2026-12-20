"""For each grouped physical line, estimate the master index at a fixed x (median over words),
and print the line-to-line shift. Usage: line_shifts.py lines.json P xref [minwords]"""
import json, sys
L = json.load(open(sys.argv[1])); P = int(sys.argv[2]); X = float(sys.argv[3])
minw = int(sys.argv[4]) if len(sys.argv) > 4 else 1
prev = None; out = []
for n, l in enumerate(L):
    if len(l['words']) < minw: continue
    vals = sorted(((w['off'] + (X - w['left']) / w['cw']) % P) for w in l['words'])
    v = vals[len(vals) // 2]
    d = None if prev is None else ((v - prev + P / 2) % P) - P / 2
    out.append((n, round(l['yc']), round(v, 1), None if d is None else round(d, 1), l['xmin'], l['xmax'], len(l['words'])))
    prev = v
for o in out: print(*o)
