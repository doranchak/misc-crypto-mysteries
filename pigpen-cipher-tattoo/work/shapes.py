"""Shape-level reading of every word: best undotted std-pigpen shape string per word,
trying several glyph counts; dot evidence per glyph reported separately."""
import os, sys, json
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from synth import score, disk
from fitword import region, fit_geo, init_geo

SHAPES = 'ABCDEFGHISTUV'
DOT = dict(zip('ABCDEFGHISTUV', 'JKLMNOPQRWXYZ'))
DOT_INV = {v: k for k, v in dict(zip('ABCDEFGHISTUV', 'JKLMNOPQRWXYZ')).items()}
SYM = dict(zip('ABCDEFGHISTUV', '⌟⊔⌞⊐□⊏⌝⊓⌜V><Λ'))

WORDS = json.load(open(sys.argv[1]))
PSF = float(sys.argv[2]) if len(sys.argv) > 2 else 16
psf = disk(PSF)


def ascend(obs, w, geo):
    w = list(w)
    geo, best = fit_geo(obs, ''.join(w), geo, PSF)
    for sweep in range(5):
        changed = False
        for i in range(len(w)):
            sc = {c: score(obs, ''.join(w[:i] + [c] + w[i + 1:]), geo, psf) for c in SHAPES}
            c = max(sc, key=sc.get)
            if sc[c] > best + 1e-6:
                w[i] = c; best = sc[c]; changed = True
        geo, best = fit_geo(obs, ''.join(w), geo, PSF)
        if not changed:
            break
    return w, best, geo


def shape_search(obs, n, geo0, manual=None):
    import random
    rnd = random.Random(n)
    inits = [['E'] * n, ['A'] * n, ['S'] * n, [rnd.choice(SHAPES) for _ in range(n)], [rnd.choice(SHAPES) for _ in range(n)]]
    if manual and len(manual) == n:
        inits.insert(0, [DOT_INV.get(c, c) for c in manual])
    best_all = None
    for ini in inits:
        w, best, geo = ascend(obs, ini, dict(geo0))
        if best_all is None or best > best_all[1]:
            best_all = (w, best, geo)
    w, best, geo = best_all
    table = []
    for i in range(n):
        sc = {c: score(obs, ''.join(w[:i] + [c] + w[i + 1:]), geo, psf) for c in SHAPES}
        top = sorted(sc.items(), key=lambda kv: -kv[1])[:3]
        dsc = score(obs, ''.join(w[:i] + [DOT[w[i]]] + w[i + 1:]), geo, psf)
        table.append((top, dsc - best))
    return ''.join(w), best, geo, table


out = {}
for key, (k, xa, xb, ns, manual) in WORDS.items():
    obs, a0, y0 = region(k, xa, xb)
    res = []
    for n in ns:
        geo = init_geo(obs, n, xa, xb, a0)
        w, best, geo, table = shape_search(obs, n, geo, manual)
        res.append((best, n, w, table, geo))
    res.sort(key=lambda r: -r[0])
    best, n, w, table, geo = res[0]
    alts = '  '.join(f'n={r[1]}:{"".join(SYM[c] for c in r[2])}({r[0]:.3f})' for r in res)
    print(f'{key:6s} {"".join(SYM[c] for c in w):10s} {w:10s} {best:.3f} | {alts}')
    for i, (top, dd) in enumerate(table):
        print(f'        {i}: ' + ' '.join(f'{SYM[c]}{c}:{s:.3f}' for c, s in top) + f'   dot{dd:+.4f}')
    out[key] = {'n': n, 'shapes': w, 'score': best, 'geo': {kk: float(v) for kk, v in geo.items()},
                'table': [[[c, s] for c, s in top] + [dd] for top, dd in table]}
json.dump(out, open(sys.argv[3] if len(sys.argv) > 3 else 'shapes_out.json', 'w'), indent=1)
