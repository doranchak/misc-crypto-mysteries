# Challenge 3: measure each blue divider as a vertical segment (x, y_top, y_bottom) and
# assign it to the symbol row(s) it covers by >= 60 %; compare with Z408 word breaks.
import sys, json
import numpy as np
from PIL import Image
from scipy import ndimage
src, cells, out = sys.argv[1], sys.argv[2], sys.argv[3]
rgb = np.array(Image.open(src).convert('RGB')).astype(int)
R, G, B = rgb[..., 0], rgb[..., 1], rgb[..., 2]
blue = (B > 150) & (B - R > 60) & (B - G > 30)
lab, n = ndimage.label(blue, structure=np.ones((3, 3)))
rows = json.load(open(cells))
segs = []
for k in range(1, n + 1):
    ys, xs = np.nonzero(lab == k)
    if ys.max() - ys.min() < 8: continue
    segs.append(dict(x=float(xs.mean()), y0=int(ys.min()), y1=int(ys.max())))
segs.sort(key=lambda s: (s['x'], s['y0']))
PT = ["ILIKEKILLINGPEOPL", "EBECAUSEITISSOMUC", "HFUNITISMOREFUNTH", "ANKILLINGWILDGAME",
      "INTHEFORRESTBECAU", "SEMANISTHEMOSTDAN", "GEROUEANAMALOFALL", "TOKILLSOMETHINGGI"]
WORDS = "I LIKE KILLING PEOPLE BECAUSE IT IS SO MUCH FUN IT IS MORE FUN THAN KILLING WILD GAME IN THE FORREST BECAUSE MAN IS THE MOST DANGEROUE ANAMAL OF ALL TO KILL SOMETHING GI".split()
# word-break positions in the 136-letter stream
brk = set(); p = 0
for w in WORDS[:-1]:
    p += len(w); brk.add(p)
assigned = {r['row']: [] for r in rows}
for s in segs:
    for r in rows:
        cov = (min(s['y1'], r['y1']) - max(s['y0'], r['y0'])) / (r['y1'] - r['y0'])
        if cov >= 0.6:
            centers = [(a + b) / 2 for a, b in r['symbols']]
            assigned[r['row']].append(sum(1 for c in centers if c < s['x']))
    s['rows'] = [r['row'] for r in rows if (min(s['y1'], r['y1']) - max(s['y0'], r['y0'])) / (r['y1'] - r['y0']) >= 0.6]
print('blue segments:', len(segs))
for s in segs: print('  x=%.0f y=%d-%d rows=%s' % (s['x'], s['y0'], s['y1'], s['rows']))
allok = True
rep = []
for r in rows:
    i = r['row']; drawn = sorted(set(assigned[i]))
    exp = sorted(j for j in range(0, 18) if (17 * (i - 1) + j) in brk and 0 < j < 17)
    rowstart = (17 * (i - 1)) in brk
    print('row', i, PT[i-1], 'drawn', drawn, 'word breaks', exp, 'row starts a word' if rowstart else '')
    rep.append(dict(row=i, drawn=drawn, expected=exp, row_starts_word=rowstart))
json.dump(dict(segments=segs, rows=rep), open(out, 'w'), indent=1)
