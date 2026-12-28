"""Measure ruled-line positions (sub-pixel) at several x positions: straightness and spacing."""
import json, os
import numpy as np
from PIL import Image
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
im = np.array(Image.open(HERE + '/images/original.png').convert('RGB')).astype(float)
blue = im[..., 2] - im[..., 0]                  # rule lines are bluish
ink = ((im[..., 0] < 70) & (im[..., 1] < 110) & (im[..., 2] > 100)) | (im.sum(2) < 250)
approx = [56, 99, 144, 194, 245, 293, 342, 391, 440, 489, 537, 584, 633, 682, 729, 776, 822, 868, 920, 967, 1017,
          1063, 1112, 1158, 1208, 1254, 1302, 1352, 1401, 1446, 1491]
xs = list(range(60, 1020, 40))
pos = np.full((len(approx), len(xs)), np.nan)
for r, y0 in enumerate(approx):
    for c, x in enumerate(xs):
        win = blue[y0 - 7:y0 + 8, x - 15:x + 15]; inkw = ink[y0 - 7:y0 + 8, x - 15:x + 15]
        if inkw.any(): continue
        prof = win.mean(1); prof = prof - np.median(prof); prof[prof < 0] = 0
        if prof.sum() < 5: continue
        pos[r, c] = y0 - 7 + (prof * np.arange(len(prof))).sum() / prof.sum()
med = np.nanmedian(pos, axis=1)
tilt = [float(np.nanmax(p) - np.nanmin(p)) for p in pos]
sp = np.diff(med)
out = {'rule_y_median': [round(float(v), 2) for v in med], 'spacing': [round(float(v), 2) for v in sp],
       'spacing_mean': round(float(sp[1:].mean()), 2), 'spacing_sd': round(float(sp[1:].std()), 2),
       'spacing_min': round(float(sp[1:].min()), 2), 'spacing_max': round(float(sp[1:].max()), 2),
       'max_within_rule_y_range_px': round(max(tilt), 2), 'median_within_rule_y_range_px': round(float(np.median(tilt)), 2),
       'lag1_autocorr_of_spacing': round(float(np.corrcoef(sp[1:-1], sp[2:])[0, 1]), 3)}
# per-x spacing pattern consistency: correlation of spacing sequence at left vs right side
L = np.nanmedian(pos[:, :6], axis=1); R = np.nanmedian(pos[:, -6:], axis=1)
out['spacing_corr_left_vs_right'] = round(float(np.corrcoef(np.diff(L)[1:], np.diff(R)[1:])[0, 1]), 3)
json.dump(out, open(HERE + '/results/rules.json', 'w'), indent=1)
print(json.dumps(out))
