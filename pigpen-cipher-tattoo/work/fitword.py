import os, sys, json, itertools
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from synth import load_strip, render, score, disk, LET
from scipy.optimize import minimize

D = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'img')
_strips = {}


def strip(k):
    if k not in _strips:
        _strips[k] = load_strip(f'{D}/m_g{k}.png')
    return _strips[k]


def region(k, xa, xb, pad=30):
    s = strip(k)
    a = max(0, xa - pad); b = min(s.shape[1], xb + pad)
    return s[15:140, a:b], a, 15


def fit_geo(obs, word, init, psf_r=16, fixn=False):
    psf = disk(psf_r)
    keys = ['x0', 'x1', 'yt', 'yb', 'shear']
    def f(v):
        g = dict(zip(keys, v)); g['sw'] = init.get('sw', 11)
        if g['x1'] - g['x0'] < 20 or g['yb'] - g['yt'] < 25: return 1.0
        return -score(obs, word, g, psf)
    v0 = np.array([init[k] for k in keys], float)
    steps = np.array([8, 8, 5, 5, 0.15])
    simplex = [v0] + [v0 + np.eye(5)[i] * steps[i] for i in range(5)]
    res = minimize(f, v0, method='Nelder-Mead', options={'xatol': 0.3, 'fatol': 1e-5, 'maxiter': 600,
                                                           'initial_simplex': np.array(simplex)})
    g = dict(zip(keys, res.x)); g['sw'] = init.get('sw', 11)
    return g, -res.fun


def letter_search(obs, word, geo, psf_r=16, sweeps=2, refit=True):
    psf = disk(psf_r)
    w = list(word)
    best = score(obs, ''.join(w), geo, psf)
    for sw in range(sweeps):
        changed = False
        for i in range(len(w)):
            sc = {}
            for c in LET:
                t = w.copy(); t[i] = c
                sc[c] = score(obs, ''.join(t), geo, psf)
            c = max(sc, key=sc.get)
            if sc[c] > best + 1e-6:
                w[i] = c; best = sc[c]; changed = True
        if refit:
            geo, best = fit_geo(obs, ''.join(w), geo, psf_r)
        if not changed: break
    # final per-position table
    table = []
    for i in range(len(w)):
        sc = {}
        for c in LET:
            t = w.copy(); t[i] = c
            sc[c] = score(obs, ''.join(t), geo, psf)
        top = sorted(sc.items(), key=lambda kv: -kv[1])[:5]
        table.append(top)
    return ''.join(w), best, geo, table


def init_geo(obs, n, xa, xb, a0):
    # rows: find top/bottom via profile
    prof = obs.clip(0).mean(1)
    rows = np.where(prof > prof.max() * 0.45)[0]
    yt, yb = rows[0] + 10, rows[-1] - 10
    return {'x0': xa - a0 + 14, 'x1': xb - a0 - 14, 'yt': float(yt), 'yb': float(yb), 'shear': 0.0, 'sw': 11}


if __name__ == '__main__':
    k = int(sys.argv[1]); xa = int(sys.argv[2]); xb = int(sys.argv[3]); word = sys.argv[4]
    psf_r = float(sys.argv[5]) if len(sys.argv) > 5 else 16
    obs, a0, y0 = region(k, xa, xb)
    geo = init_geo(obs, len(word), xa, xb, a0)
    geo, sc = fit_geo(obs, word, geo, psf_r)
    print('init', word, round(sc, 4), {kk: round(v, 1) for kk, v in geo.items()})
    w, best, geo, table = letter_search(obs, word, geo, psf_r)
    print('best', w, round(best, 4), {kk: round(v, 1) for kk, v in geo.items()})
    for i, t in enumerate(table):
        print(i, ' '.join(f'{c}:{s:.3f}' for c, s in t))
