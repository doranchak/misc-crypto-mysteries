"""Score candidate readings for one word region, each with its own geometry fit.
usage: cand.py words.json KEY CAND1 CAND2 ...   (std pigpen letters A-Z)"""
import os, sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fitword import region, fit_geo, init_geo
from synth import score, disk
W = json.load(open(sys.argv[1])); key = sys.argv[2]
k, xa, xb = W[key][:3]
obs, a0, y0 = region(k, xa, xb)
out = []
for c in sys.argv[3:]:
    best = None
    for dx in (0, -10, 10):
        g = init_geo(obs, len(c), xa + dx, xb + dx, a0)
        g, s = fit_geo(obs, c, g, 16)
        if best is None or s > best[0]: best = (s, g)
    out.append((best[0], c))
for s, c in sorted(out, reverse=True):
    print(f'{key} {c:12s} {s:.4f}')
