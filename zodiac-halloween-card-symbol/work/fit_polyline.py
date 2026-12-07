"""Trace the Halloween-card symbol: fit a 5-vertex zigzag to the main stroke,
locate the F-tick (pixels left over) and the four dots. Writes data/trace.json."""
import cv2, numpy as np, json
from scipy.optimize import minimize

def seg_dist(P, a, b):
    ab = b - a; t = np.clip(((P - a) @ ab) / (ab @ ab), 0, 1)
    return np.linalg.norm(P - (a + t[:, None] * ab), axis=1)

def poly_dist(P, V):
    return np.min(np.stack([seg_dist(P, V[i], V[i+1]) for i in range(len(V)-1)]), axis=0)

def fit(P, V0, cap=6.0):
    def f(x):
        d = poly_dist(P, x.reshape(-1, 2))
        return np.sum(np.minimum(d, cap) ** 2)
    r = minimize(f, V0.ravel(), method='Powell', options={'maxiter': 20000, 'xtol': 1e-3, 'ftol': 1e-6})
    return r.x.reshape(-1, 2)

def main():
  out = {}
  # --- envelope copy: black on white ---
  g = cv2.imread('img/Card_symbol_2.png', cv2.IMREAD_GRAYSCALE)
  ink = (g < 128).astype(np.uint8)
  n, lab, st, ce = cv2.connectedComponentsWithStats(ink, 8)
  comps = sorted([(st[i, 4], i) for i in range(1, n)], reverse=True)
  main = comps[0][1]
  ys, xs = np.nonzero(lab == main); P = np.c_[xs, ys].astype(float)
  V0 = np.array([[55, 85], [105, 50], [222, 160], [370, 30], [435, 72]], float)
  V = fit(P, V0)
  d = poly_dist(P, V)
  tick = P[d > 9]
  dots = [ce[i].tolist() for a, i in comps[1:] if a < 800]
  zc = [ce[i].tolist() for a, i in comps[1:] if a >= 800]
  out['envelope'] = dict(size=list(g.shape[::-1]), vertices=V.round(1).tolist(), stroke_halfwidth=float(np.median(d[d < 9])),
                         tick_pixels=tick.round().astype(int).tolist(), dots=dots, Z=zc)
  # --- card copy: white on dark photo ---
  g1 = cv2.imread('img/Card_symbol_1.png', cv2.IMREAD_GRAYSCALE)
  b = cv2.GaussianBlur(g1, (5, 5), 0)
  _, th = cv2.threshold(b, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
  th = cv2.morphologyEx(th, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
  n, lab, st, ce = cv2.connectedComponentsWithStats((th > 0).astype(np.uint8), 8)
  comps = sorted([(st[i, 4], i) for i in range(1, n)], reverse=True)
  print('card comps', [(a, st[i, :4].tolist()) for a, i in comps[:10]])
  cv2.imwrite('/private/tmp/claude-501/-Users-doranchak-projects-github-misc-crypto-mysteries/b7eb5d62-a91f-4547-a796-3fab796a2262/scratchpad/card_th.png', th)
  main = comps[0][1]
  ys, xs = np.nonzero(lab == main); P = np.c_[xs, ys].astype(float)
  V0 = np.array([[55, 128], [105, 92], [205, 205], [355, 68], [420, 140]], float)
  V1 = fit(P, V0)
  d = poly_dist(P, V1)
  tick1 = P[d > 12]
  dots1 = [ce[i].tolist() for a, i in comps[1:] if 150 < a < 2000]
  out['card'] = dict(size=list(g1.shape[::-1]), vertices=V1.round(1).tolist(), stroke_halfwidth=float(np.median(d[d < 12])),
                     tick_pixels=tick1.round().astype(int).tolist(), dots=dots1)
  json.dump(out, open('data/trace_raw.json', 'w'))
  for k in out:
      print(k, 'V=', out[k]['vertices'], 'dots=', np.round(out[k]['dots'], 1).tolist(), 'tick n=', len(out[k]['tick_pixels']),
            'tick bbox', (np.min(out[k]['tick_pixels'], 0).tolist(), np.max(out[k]['tick_pixels'], 0).tolist()) if out[k]['tick_pixels'] else None)


if __name__ == '__main__':
    main()
