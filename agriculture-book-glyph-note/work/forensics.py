"""Simple image checks: JPEG 8x8 blockiness, noise in blank paper, colour count of ink."""
import json, os
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
img = Image.open(HERE + '/images/original.png')
im = np.array(img.convert('RGB')).astype(float)
Y = 0.299 * im[..., 0] + 0.587 * im[..., 1] + 0.114 * im[..., 2]
out = {'size': img.size, 'mode': img.mode, 'png_exif_bytes': len(img.info.get('exif', b''))}
# JPEG blockiness: |diff| at each column phase mod 8
dx = np.abs(np.diff(Y, axis=1)).mean(0); dy = np.abs(np.diff(Y, axis=0)).mean(1)
px = [float(dx[p::8].mean()) for p in range(8)]; py = [float(dy[p::8].mean()) for p in range(8)]
out['blockiness_col_phase_ratio'] = round(max(px) / np.median(px), 3)
out['blockiness_row_phase_ratio'] = round(max(py) / np.median(py), 3)
# noise in blank paper: patches with no ink and no rule
ink = ((im[..., 0] < 70) & (im[..., 1] < 110) & (im[..., 2] > 100)) | (im.sum(2) < 250)
rule = (im[..., 2] - im[..., 0]) > 25
bad = ndi.binary_dilation(ink | rule, iterations=4)
hp = Y - ndi.uniform_filter(Y, 5)
vals = hp[~bad]
out['blank_paper_highpass_sd'] = round(float(vals.std()), 3)
out['blank_paper_luma_mean'] = round(float(Y[~bad].mean()), 2)
out['blank_paper_luma_sd'] = round(float(Y[~bad].std()), 3)
# large-scale illumination gradient (photos usually show vignetting / uneven light)
blur = ndi.uniform_filter(np.where(bad, np.nan, Y), 1)
q = []
for (y0, y1) in [(0, 512), (512, 1024), (1024, 1536)]:
    for (x0, x1) in [(50, 370), (370, 690), (690, 1024)]:
        m = ~bad[y0:y1, x0:x1]; q.append(float(Y[y0:y1, x0:x1][m].mean()))
out['luma_3x3_grid'] = [round(v, 1) for v in q]
out['luma_grid_range'] = round(max(q) - min(q), 2)
json.dump(out, open(HERE + '/results/forensics.json', 'w'), indent=1)
print(json.dumps(out))
