"""Shape measurements for both copies: segment lengths, angles, V depth, F-tick direction,
dot positions in a frame tied to the V. Writes data/trace.json (used by the page)."""
import cv2, json, numpy as np
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fit_polyline import poly_dist
raw = json.load(open('data/trace_raw.json'))
boxes = {'envelope': ('img/Card_symbol_2.png', False, (318, 62, 362, 100)), 'card': ('img/Card_symbol_1.png', True, (305, 115, 365, 165))}
out = {}
for c, (fn, white, (x0, y0, x1, y1)) in boxes.items():
    g = cv2.imread(fn, cv2.IMREAD_GRAYSCALE)
    if white:
        b = cv2.GaussianBlur(g, (5, 5), 0); _, m = cv2.threshold(b, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
    else:
        m = ((g < 128) * 255).astype(np.uint8)
    ys, xs = np.nonzero(m[y0:y1, x0:x1]); P = np.c_[xs + x0, ys + y0].astype(float)
    V = np.array(raw[c]['vertices']); hw = raw[c]['stroke_halfwidth']
    d = poly_dist(P, V); T = P[d > 2.2 * hw]
    mu = T.mean(0); w, vec = np.linalg.eigh(np.cov((T - mu).T)); ax = vec[:, -1]
    proj = (T - mu) @ ax; ends = [mu + ax * proj.min(), mu + ax * proj.max()]
    ends.sort(key=lambda p: p[0])
    seg = np.diff(V, axis=0); L = np.hypot(*seg.T)
    ang = np.degrees(np.arctan2(-seg[:, 1], seg[:, 0]))          # math convention, y up
    def interior(i):
        a, b = V[i - 1] - V[i], V[i + 1] - V[i]
        return float(np.degrees(np.arccos(a @ b / np.linalg.norm(a) / np.linalg.norm(b))))
    tick_dir = np.degrees(np.arctan2(-(ends[1][1] - ends[0][1]), ends[1][0] - ends[0][0]))
    tips_y = (V[0, 1] + V[4, 1]) / 2; peaks_y = (V[1, 1] + V[3, 1]) / 2
    # dots in a V frame: origin = bottom vertex, x along the line joining the peaks, unit = half the peak-to-peak distance
    o = V[2]; e = (V[3] - V[1]); half = np.linalg.norm(e) / 2; ex = e / np.linalg.norm(e); ey = np.array([ex[1], -ex[0]])
    dots = sorted(raw[c]['dots'], key=lambda p: (p[1] > o[1] - 0.45 * (o[1] - peaks_y), p[0]))
    frame = [[round(float((np.array(p) - o) @ ex / half), 3), round(float((np.array(p) - o) @ ey / half), 3)] for p in dots]
    out[c] = dict(image=fn, size=raw[c]['size'], vertices=V.round(1).tolist(), stroke_halfwidth=round(hw, 2), dots=np.round(dots, 1).tolist(),
                  tick=[np.round(p, 1).tolist() for p in ends], segment_lengths_rel=(L / L.sum()).round(3).tolist(),
                  segment_angles_deg=ang.round(1).tolist(), interior_angles_deg=dict(left_peak=round(interior(1), 1), bottom=round(interior(2), 1), right_peak=round(interior(3), 1)),
                  tick_angle_deg=round(float(tick_dir), 1), right_wing_angle_deg=round(float(ang[3]), 1),
                  tick_vs_wing_deg=round(float(tick_dir - ang[3]), 1), tick_vs_stem_deg=round(float(ang[2] - tick_dir), 1),
                  depth_ratio=round(float((V[2, 1] - tips_y) / (tips_y - peaks_y)), 2), dots_in_V_frame=frame)
    if 'Z' in raw[c]: out[c]['Z'] = raw[c]['Z']
    print(c, json.dumps({k: v for k, v in out[c].items() if k not in ('image', 'size', 'vertices', 'dots')}))
json.dump(out, open('data/trace.json', 'w'), indent=1)
