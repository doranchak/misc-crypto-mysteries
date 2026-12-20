"""Find the local extremes of the bottom hem, measure them, and test the obvious 'code' readings
(levels, Morse with either polarity). Prints numbers only."""
import json
import numpy as np
from scipy.signal import find_peaks
from scipy.ndimage import gaussian_filter1d

d = json.load(open('results/silhouette.json'))
b = {int(k): v for k, v in d['bottom'].items()}
x0, x1 = 180, 1024                      # between the two steep side walls
xs = np.arange(x0, x1 + 1)
y = np.array([b[x] for x in xs])
ys = gaussian_filter1d(y, 1.5)
out = []
# dark notches = edge goes UP (smaller y) -> peaks of -y ; white drips = peaks of +y
up, pu = find_peaks(-ys, prominence=6)
dn, pd = find_peaks(ys, prominence=6)
def flat_runs(yy, tol=0.6, minlen=12):
    """near-horizontal runs (|slope| small) of at least minlen px"""
    sl = np.abs(np.gradient(yy))
    runs = []; s = None
    for i, v in enumerate(sl):
        if v < tol and s is None: s = i
        if (v >= tol or i == len(sl) - 1) and s is not None:
            if i - s >= minlen: runs.append((s, i))
            s = None
    return runs
out.append('UP notches (dark tooth into the bust): x, y_tip, prominence, width at half prominence')
for i, k in enumerate(up):
    out.append('  x=%d y=%.1f prom=%.1f' % (xs[k], ys[k], pu['prominences'][i]))
out.append('DOWN drips (white tongue): x, y_tip, prominence')
for i, k in enumerate(dn):
    out.append('  x=%d y=%.1f prom=%.1f' % (xs[k], ys[k], pd['prominences'][i]))
out.append('near-flat runs (|dy/dx|<0.6, >=12 px): x_start-x_end, mean y, slope')
for s, e in flat_runs(ys):
    seg = ys[s:e]; sl = np.polyfit(np.arange(len(seg)), seg, 1)[0]
    out.append('  %d-%d (%d px) y=%.1f slope=%.3f' % (xs[s], xs[e], e - s, seg.mean(), sl))
# Level clustering of all extreme y values
ext = np.sort(np.r_[ys[up], ys[dn]])
out.append('all tip heights sorted: ' + ' '.join('%.1f' % v for v in ext))
gaps = np.diff(ext)
out.append('gaps between sorted tip heights: ' + ' '.join('%.1f' % g for g in gaps))
open('results/hem_features.txt', 'w').write('\n'.join(out) + '\n')
print('\n'.join(out))
