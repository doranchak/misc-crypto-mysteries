"""Transcribe the original 1920x1080 image: glyph strokes by sampling the 8 lattice segments of each glyph
component; marks (filled dot, hollow circle, vertical tick, horizontal dash) by component shape, with
positions normalised to the line's cell (u = (x - left of line grid)/s ; v = (y - cell top)/s).
Usage: orig_transcribe.py original.png components.json out.json"""
import sys, json, collections, numpy as np
from PIL import Image
a = np.array(Image.open(sys.argv[1]).convert('L')).astype(float)
ink = a < 110
C = json.load(open(sys.argv[2]))
S = 73.5
SEG = {'T': ((0, 0), (1, 0)), 'B': ((0, 1), (1, 1)), 'L': ((0, 0), (0, 1)), 'R': ((1, 0), (1, 1)),
       'M': ((0, .5), (1, .5)), 'C': ((.5, 0), (.5, 1)), 'D': ((0, 0), (1, 1)), 'U': ((0, 1), (1, 0))}
big = [c for c in C if max(c['w'], c['h']) >= 40]
small = [c for c in C if max(c['w'], c['h']) < 40]
# line tops: cluster big y0
tops = sorted({c['y0'] for c in big}); lines = []
for t in tops:
    if not lines or t - lines[-1][-1] > 20: lines.append([t])
    else: lines[-1].append(t)
LT = [collections.Counter(c['y0'] for c in big if g[0] <= c['y0'] <= g[-1]).most_common(1)[0][0] for g in lines]
def line_of(y):
    return min(range(len(LT)), key=lambda i: abs(y - (LT[i] + 3 + S / 2)))
out = {i + 1: [] for i in range(len(LT))}
for c in big:
    li = line_of(c['cy']); Y = LT[li] + 3
    X = c['x0'] + 3 if c['w'] > 40 else c['cx'] - S / 2
    strokes = []; scores = {}
    for k, ((x0, y0), (x1, y1)) in SEG.items():
        ts = np.linspace(0.2, 0.8, 25)
        if k in 'MC':   # centre bars: avoid the crossing point too
            ts = np.concatenate([np.linspace(0.12, 0.38, 12), np.linspace(0.62, 0.88, 12)])
        if k in 'DU':
            ts = np.concatenate([np.linspace(0.12, 0.4, 12), np.linspace(0.6, 0.88, 12)])
        pts = [(Y + (y0 + (y1 - y0) * t) * S, X + (x0 + (x1 - x0) * t) * S) for t in ts]
        f = np.mean([ink[int(round(py)) - 3:int(round(py)) + 4, int(round(px)) - 3:int(round(px)) + 4].any() for py, px in pts])
        scores[k] = round(float(f), 2)
        if f > 0.8: strokes.append(k)
    out[li + 1].append({'kind': 'glyph', 'x': round(X, 1), 'Y': Y, 'name': ''.join(s for s in 'TLRMCBDU' if s in strokes),
                        'scores': scores, 'id': c['id']})
for c in small:
    li = line_of(c['cy']); Y = LT[li] + 3
    w, h, f = c['w'], c['h'], c['fill']
    if w >= 18 and h >= 18: kind = 'dot' if f > 0.7 else 'ring'
    elif h > w: kind = 'vtick'
    else: kind = 'hdash'
    out[li + 1].append({'kind': kind, 'x': c['cx'], 'cy': c['cy'], 'v': round((c['cy'] - Y) / S, 2),
                        'x0': c['x0'], 'x1': c['x1'], 'y0': c['y0'], 'y1': c['y1'], 'id': c['id']})
for li in out: out[li].sort(key=lambda d: d['x'])
json.dump({'line_tops': LT, 'S': S, 'lines': out}, open(sys.argv[3], 'w'), indent=1)
for li, items in out.items():
    print(f'L{li} top {LT[li-1]}')
    for d in items:
        if d['kind'] == 'glyph':
            amb = {k: v for k, v in d['scores'].items() if 0.2 < v < 0.95}
            print(f"   G {d['name']:6s} x={d['x']:7.1f}  {'AMB ' + str(amb) if amb else ''}")
        else:
            print(f"   {d['kind']:5s} x={d['x']:7.1f} v={d['v']:5.2f}  [{d['x0']}-{d['x1']}, {d['y0']}-{d['y1']}]")
