"""Calibration for the substitution CSP: run the same search (longest word as a 'name', then one
more name) on English-like gibberish texts with the scroll's word lengths."""
import sys, json, itertools; sys.path.insert(0, '.')
from common import *
from monosub_csp import *
top, web2 = load_dicts(); gib = Gibberish(seed=91); res = []
for t in range(8):
    words = gib.text()
    c = candidates(words, top); name = 11
    r = {'K1': None, 'K2_sets_with_solutions': 0, 'K2_timeouts': 0}
    sols, to = solve_timed(words, c, {name}, 50, 30); r['K1'] = len(sols); r['K1_timeout'] = to
    for x in range(11):
        sols, to = solve_timed(words, c, {name, x}, 50, 20)
        r['K2_sets_with_solutions'] += bool(sols); r['K2_timeouts'] += to
    res.append(r); print(t, r, flush=True)
json.dump(res, open('out_csp_null.json', 'w'), indent=1)
