# List strong residual blobs (unexplained ink '+', excess model ink '-') per line after the fit.
import sys, json, numpy as np
from scipy.ndimage import gaussian_filter, maximum_filter
sys.path.insert(0, sys.argv[3])
fit = json.load(open(sys.argv[4]))
import fit_lines_core as F
for L, items in sorted(F.lines.items()):
    f = fit[str(L)]; oy = int(np.floor(F.YS[L])) - 3
    obs = F.DK[oy:oy+F.H, :F.W]
    e, pred, c = F.fitgain(F.render(items, f['xs'], f['Y'], f['dyb'], oy), obs)
    R = gaussian_filter(obs - pred, 0.6)
    out = []
    for sign in (1, -1):
        Rs = sign*R
        mx = maximum_filter(Rs, size=3)
        ys, xs = np.where((Rs == mx) & (Rs > 0.09))
        for y, x in zip(ys, xs):
            out.append((x+0.5, y+oy+0.5, sign*Rs[y, x]))
    out.sort()
    print(f'L{L}: ' + '  '.join(f'{"+" if v > 0 else "-"}({x:.0f},{y-f["Y"]:+.1f}){abs(v):.2f}' for x, y, v in out))
