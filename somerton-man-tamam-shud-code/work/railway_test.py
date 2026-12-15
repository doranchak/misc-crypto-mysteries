"""Test of the 'railway itinerary' reading (Nathan Tracey, Medium Dec 2025): are the code's letters
unusually easy to route through nearby Adelaide-area stations?  For each line we find the route (one station
per letter, station name starting with that letter, revisits allowed) that minimises the total distance, and
compare its mean leg with the same optimum for within-line shuffles of the same letters.
Stations: Wikidata railway stations in South Australia within 60 km of Adelaide (tram stops removed);
'Queenstown' added by hand because the reading needs a Q.
Usage: python3 railway_test.py -> ../results/railway_test.json"""
import json, os, sys, math, random, re
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import VARIANTS
H = os.path.dirname(os.path.abspath(__file__)); R = os.path.join(H, '..', 'results')
d = json.load(open(os.path.join(H, '..', 'src', 'stations', 'wikidata_sa_stations.json')))['results']['bindings']
st = {}
for x in d:
    name = x['sLabel']['value']
    if re.search(r'tram|stop \d|^stop|terminal|interchange', name, re.I): continue
    m = re.match(r'Point\(([-0-9.]+) ([-0-9.]+)\)', x['coord']['value']); lon, lat = float(m.group(1)), float(m.group(2))
    st[name] = (lat, lon)
st['Queenstown (added)'] = (-34.858, 138.513)
def km(a, b):
    la1, lo1, la2, lo2 = map(math.radians, (*a, *b))
    return 6371 * math.acos(min(1, math.sin(la1) * math.sin(la2) + math.cos(la1) * math.cos(la2) * math.cos(lo1 - lo2)))
ADL = (-34.9211, 138.5961)
near = {n: p for n, p in st.items() if km(p, ADL) < 60 and n[0].isalpha()}
by = {}
for n, p in near.items(): by.setdefault(n[0].upper(), []).append((n, p))
def best_route(s):
    """DP over letters; returns (mean leg km, route) minimising total distance; None if a letter has no station."""
    if any(c not in by for c in s): return None
    prev = {i: (0.0, [n]) for i, (n, p) in enumerate(by[s[0]])}
    for a, b in zip(s, s[1:]):
        cur = {}
        for j, (nb, pb) in enumerate(by[b]):
            bestv = None
            for i, (na, pa) in enumerate(by[a]):
                v = prev[i][0] + km(pa, pb)
                if bestv is None or v < bestv[0]: bestv = (v, prev[i][1] + [nb])
            cur[j] = bestv
        prev = cur
    v, route = min(prev.values(), key=lambda x: x[0])
    return v / (len(s) - 1), route
random.seed(1948)
out = dict(n_stations=len(near), letters_available=sorted(by), per_letter={k: len(v) for k, v in sorted(by.items())}, lines={})
for line in VARIANTS['police']:
    r = best_route(line)
    perms = [best_route(''.join(random.sample(line, len(line)))) for _ in range(300)]
    pm = np.array([p[0] for p in perms if p])
    rnd = [best_route(''.join(random.choice(sorted(by)) for _ in line)) for _ in range(300)]
    rm = np.array([p[0] for p in rnd if p])
    out['lines'][line] = dict(mean_leg_km=r[0], route=r[1], perm_mean=float(pm.mean()), perm_frac_shorter=float((pm < r[0]).mean()),
                              random_letters_mean=float(rm.mean()), random_frac_shorter=float((rm < r[0]).mean()))
    print(line, 'code mean leg %.1f km; shuffled %.1f (%.0f%% shorter); random letters %.1f' % (r[0], pm.mean(), 100 * (pm < r[0]).mean(), rm.mean()))
json.dump(out, open(os.path.join(R, 'railway_test.json'), 'w'), indent=1)
print('stations', len(near), out['per_letter'])
