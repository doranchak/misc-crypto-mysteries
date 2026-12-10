"""Score dictionary words against each word image via linear blurred-stroke features.
usage: dictscore.py words.json psf_r out.json lang1,lang2,...
Each word region: for each candidate glyph count n, fit geometry (multi-start shape
ascent), then build per-cell blurred feature images (top/bottom bars, cell-boundary
verticals, 4 chevrons, dots). A candidate's image is the union-sum of its features;
its score is the Pearson correlation with the photo region.
"""
import os, sys, json, unicodedata, random
import numpy as np
from PIL import Image, ImageDraw
from scipy.signal import fftconvolve
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from synth import disk, GRID, XS, DOTTED, score
from fitword import region, fit_geo, init_geo

SHAPES = 'ABCDEFGHISTUV'
WL = os.environ.get('WORDLISTS', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'wordlists'))  # hermitdave/FrequencyWords xx_50k lists, renamed xx.txt


def ascend(obs, w, geo, psf_r, psf):
    w = list(w)
    geo, best = fit_geo(obs, ''.join(w), geo, psf_r)
    for _ in range(4):
        changed = False
        for i in range(len(w)):
            sc = {c: score(obs, ''.join(w[:i] + [c] + w[i + 1:]), geo, psf) for c in SHAPES}
            c = max(sc, key=sc.get)
            if sc[c] > best + 1e-6:
                w[i] = c; best = sc[c]; changed = True
        geo, best = fit_geo(obs, ''.join(w), geo, psf_r)
        if not changed:
            break
    return ''.join(w), best, geo


def feat_images(H, W, n, g, psf, ss=3):
    x0, x1, yt, yb, shear, sw = g['x0'], g['x1'], g['yt'], g['yb'], g['shear'], g['sw']
    w = (x1 - x0) / n; yc = (yt + yb) / 2
    def P(x, y): return ((x + shear * (yc - y)) * ss, y * ss)
    lw = max(1, int(round(sw * ss)))
    names, imgs = [], []
    def draw(segs=None, poly=None, dot=None):
        im = Image.new('L', (W * ss, H * ss), 0); d = ImageDraw.Draw(im)
        if segs:
            for a, b in segs: d.line([P(*a), P(*b)], fill=255, width=lw)
        if poly: d.line([P(*p) for p in poly], fill=255, width=lw, joint='curve')
        if dot:
            px, py = P(*dot); r = sw * 0.75 * ss
            d.ellipse([px - r, py - r, px + r, py + r], fill=255)
        a = np.asarray(im.resize((W, H), Image.BOX), float) / 255
        return fftconvolve(a, psf, mode='same')
    for j in range(n + 1):
        xa = x0 + j * w
        names.append(('V', j)); imgs.append(draw(segs=[((xa, yt), (xa, yb))]))
    for i in range(n):
        a = x0 + i * w; b = a + w; m = (a + b) / 2
        names.append(('T', i)); imgs.append(draw(segs=[((a, yt), (b, yt))]))
        names.append(('B', i)); imgs.append(draw(segs=[((a, yb), (b, yb))]))
        names.append(('v', i)); imgs.append(draw(poly=[(a, yt), (m, yb), (b, yt)]))
        names.append(('^', i)); imgs.append(draw(poly=[(a, yb), (m, yt), (b, yb)]))
        names.append(('>', i)); imgs.append(draw(poly=[(a, yt), (b, yc), (a, yb)]))
        names.append(('<', i)); imgs.append(draw(poly=[(b, yt), (a, yc), (b, yb)]))
        names.append(('dg', i)); imgs.append(draw(segs=[((m - 0.17 * w, yc), (m + 0.17 * w, yc))]))
        names.append(('dv', i)); imgs.append(draw(dot=(m, yt + 0.32 * (yb - yt))))
        names.append(('d^', i)); imgs.append(draw(dot=(m, yb - 0.32 * (yb - yt))))
        names.append(('d>', i)); imgs.append(draw(dot=(a + 0.32 * w, yc)))
        names.append(('d<', i)); imgs.append(draw(dot=(b - 0.32 * w, yc)))
    return names, np.array([im.ravel() for im in imgs])


def word_feats(word, n, idx):
    f = np.zeros(len(idx))
    for i, c in enumerate(word):
        if c in GRID:
            s = GRID[c]
            if 't' in s: f[idx[('T', i)]] = 1
            if 'b' in s: f[idx[('B', i)]] = 1
            if 'l' in s: f[idx[('V', i)]] = 1
            if 'r' in s: f[idx[('V', i + 1)]] = 1
            if c in DOTTED: f[idx[('dg', i)]] = 1
        else:
            s = XS[c]
            f[idx[(s, i)]] = 1
            if c in DOTTED: f[idx[('d' + s, i)]] = 1
    return f


def norm_word(w):
    w = unicodedata.normalize('NFKD', w)
    w = ''.join(ch for ch in w if not unicodedata.combining(ch))
    w = w.upper().replace('Æ', 'AE').replace('Œ', 'OE').replace('ß', 'SS').replace('Ø', 'O').replace('Ł', 'L')
    return w if w.isalpha() and w.isascii() else None


def load_lang(l, topk=40000):
    out = {}
    for line in open(f'{WL}/{l}.txt', encoding='utf-8'):
        p = line.split()
        if len(p) < 2: continue
        w = norm_word(p[0])
        if not w: continue
        if w not in out: out[w] = int(p[1])
        if len(out) >= topk: break
    return out


if __name__ == '__main__':
    WORDS = json.load(open(sys.argv[1])); psf_r = float(sys.argv[2]); outp = sys.argv[3]
    langs = sys.argv[4].split(',')
    only = sys.argv[5].split(',') if len(sys.argv) > 5 else None
    psf = disk(psf_r)
    lex = {l: load_lang(l) for l in langs}
    result = {}
    for key, (k, xa, xb, ns, manual) in WORDS.items():
        if only and key not in only: continue
        obs, a0, y0 = region(k, xa, xb)
        o = obs.ravel() - obs.mean(); on = np.sqrt((o * o).sum())
        result[key] = {}
        for n in ns:
            rnd = random.Random(n)
            inits = [['E'] * n, ['S'] * n, [rnd.choice(SHAPES) for _ in range(n)]]
            if manual and len(manual) == n: inits.insert(0, list(manual))
            best = None
            for ini in inits:
                w, sc, geo = ascend(obs, ini, init_geo(obs, n, xa, xb, a0), psf_r, psf)
                if best is None or sc > best[1]: best = (w, sc, geo)
            shapes_best, sc_best, geo = best
            names, F = feat_images(obs.shape[0], obs.shape[1], n, geo, psf)
            idx = {nm: i for i, nm in enumerate(names)}
            Fm = F - F.mean(1, keepdims=True)
            G = Fm @ Fm.T; c = Fm @ o
            entry = {'shape_best': shapes_best, 'shape_score': sc_best, 'geo': {a: float(b) for a, b in geo.items()}, 'langs': {}}
            for l in langs:
                cands = [w for w in lex[l] if len(w) == n]
                if not cands: continue
                Fw = np.array([word_feats(w, n, idx) for w in cands])
                num = Fw @ c
                den = np.sqrt(np.einsum('ij,jk,ik->i', Fw, G, Fw)) * on + 1e-9
                s = num / den
                order = np.argsort(-s)[:15]
                entry['langs'][l] = [(cands[i], float(s[i]), lex[l][cands[i]]) for i in order]
            result[key][n] = entry
            print(key, n, shapes_best, round(sc_best, 3), flush=True)
    json.dump(result, open(outp, 'w'), indent=0)
