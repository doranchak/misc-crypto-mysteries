"""Check u/GIRASOL-GRU's solution against the photo strips.

The strips (img/m_g*.png) were made by turning the four columns sideways and
mirroring them, which reflects every glyph across a diagonal.  synth.py draws
the key as I first assumed it (S top, T left).  Reflected across the diagonal,
the solver's key (T top, S left, U right, V bottom; W top, X left, Y right,
Z bottom) gives the swaps in FRAME below.  So the true text is drawn by
rendering FRAME(word) with synth.py.

  python3 solution_fit.py            -> solution_fit.json + table on stdout
"""
import os, sys, json
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from fitword import region, fit_geo, init_geo
from synth import disk, score

PAIRS = ['BD', 'CG', 'FH', 'KM', 'LP', 'OQ', 'UV', 'WX', 'YZ']
FRAME = {c: c for c in 'ABCDEFGHIJKLMNOPQRSTUVWXYZ'}
for a, b in PAIRS:
    FRAME[a], FRAME[b] = b, a


def frame(word):
    return ''.join(FRAME[c] for c in word)


# segment -> word of the solution (tattoo spelling: no accents, no apostrophes)
SOL = {
    '1.1': 'UN', '1.2': 'JOUR', '1.3': 'JIR', '1.4': 'AI', '1.5': 'VIVRE', '1.6': 'DANS',
    '1.7': 'LES', '1.8': 'REVES', '1.9': 'OU',
    '2.1': 'EN', '2.2': 'THEORIE', '2.3': 'PARCE', '2.4': 'QUE', '2.5': 'LA', '2.6': 'BAS',
    '2.7': 'IL', '2.8': 'N', '2.9': 'Y', '2.10': 'A',
    '3.1': 'PAS', '3.2': 'DE', '3.3': 'REGLES', '3.4': 'ET', '3.5': 'QUE', '3.6': 'TOUT',
    '3.7': 'SE', '3.8': 'PASSE', '3.9': 'BIEN',
    '4.1': 'LIBRE', '4.2': 'ET', '4.3': 'EN', '4.4': 'VIE', '4.5': 'CAR', '4.6': 'JE',
    '4.7': 'NE', '4.8': 'REGRETTE', '4.9': 'RIEN',
}
# extra hypotheses (true-key spelling) scored on the same box
EXTRA = {
    '1.3': ['JI', 'J', 'JIRA'], '1.4': ['RAI', 'IRAI', 'A'],
    '4.8': ['RECRETTE'],   # = the C-shaped G my earlier fit drew
}
# 1.3 holds J, an apostrophe mark, then IR; equal cells fit it poorly, but J
# alone (box 690-780) fits r = 0.862.

words = json.load(open(os.path.join(HERE, 'words.json')))
old = {w['key']: w for w in json.load(open(os.path.join(HERE, 'transcription.json')))}


def fit(key, rd):
    k, xa, xb = words[key][:3]
    obs, a0, y0 = region(k, xa, xb)
    best = None
    for dx in (0, -10, 10):
        g = init_geo(obs, len(rd), xa + dx, xb + dx, a0)
        g, s = fit_geo(obs, rd, g, 16)
        if best is None or s > best[0]:
            best = (s, g)
    s, g = best
    geo = {'x0': g['x0'] + a0, 'x1': g['x1'] + a0, 'yt': g['yt'] + y0, 'yb': g['yb'] + y0,
           'shear': g['shear'], 'sw': g['sw']}
    return round(s, 4), {kk: round(float(v), 2) for kk, v in geo.items()}


out = {}
for key, w in SOL.items():
    s, geo = fit(key, frame(w))
    o = old[key]
    ex = {}
    for e in EXTRA.get(key, []):
        if e != w:
            ex[e] = float(fit(key, frame(e))[0])
    out[key] = {'word': w, 'frame': frame(w), 'score': float(s), 'geo': geo,
                'old': o['render'], 'old_score': o['score'], 'extra': ex}
    print(f"{key:5} {w:9} frame={frame(w):9} r={s:.3f} | old {o['render']:9} r={o['score']:.3f} "
          f"{'+' if s >= o['score'] - 0.005 else '-'}  {ex if ex else ''}")
json.dump(out, open(os.path.join(HERE, 'solution_fit.json'), 'w'), indent=1)
