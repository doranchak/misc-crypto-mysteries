"""Glyph-template OCR for the scrolling number video (u/Mrfriedk42, 2020).
Ink runs (column-connected glyphs) are classified by normalised cross-correlation
against digit templates (single digits 0,1,2,3,4,5,7,9 and touching pairs such as
'23','24','20'); the digit stream is then parsed with the number grammar
(1+3/9 -> 13/19, 2+0/3/4 -> 20/23/24, else single digit)."""
import cv2, numpy as np

THR = 90
H = 34           # crop height around a text band

def ink(img):
    return img.max(axis=2) if img.ndim == 3 else img

def bands(g, minh=24, maxh=40):
    bw = g > THR
    prof = bw.sum(axis=1)
    on = prof > 5
    out = []; s = None
    for y, v in enumerate(on):
        if v and s is None: s = y
        if (not v) and s is not None:
            out.append((s, y)); s = None
    if s is not None: out.append((s, len(on)))
    res = []
    for (a, b) in out:
        full = a > 3 and b < g.shape[0] - 3
        res.append((a, b, full and minh <= b - a <= maxh))
    return res

def separators(g):
    """rows of the dark page-separator bar: most pixels in the dim 18..75 range"""
    dim = ((g > 18) & (g < 75)).mean(axis=1)
    rows = np.where(dim > 0.45)[0]
    segs = []
    for y in rows:
        if segs and y - segs[-1][1] <= 2: segs[-1][1] = int(y)
        else: segs.append([int(y), int(y)])
    return [(a, b) for a, b in segs if b - a >= 10]

def runs(g, a, b):
    y0 = max(0, a - 2)
    band = g[y0:y0 + H].astype(np.float32)
    bw = band > THR
    col = bw.sum(axis=0) > 0
    xs = np.where(col)[0]
    if len(xs) == 0: return []
    out = []; s = xs[0]; p = xs[0]
    for x in xs[1:]:
        if x - p > 1:
            out.append((s, p + 1)); s = x
        p = x
    out.append((s, p + 1))
    return [(int(x0), int(x1), band[:, max(0, x0 - 2):x1 + 2]) for x0, x1 in out]

def _norm(c):
    c = c - c.mean(); n = np.sqrt((c * c).sum())
    return c / n if n > 0 else c

def score(crop, tmpl):
    """max NCC over small shifts (+-3 px x, +-2 px y)"""
    hc, wc = crop.shape; ht, wt = tmpl.shape
    if abs(wc - wt) > 7: return -1.0
    h = min(hc, ht)
    W = max(wc, wt) + 8
    A = np.zeros((h + 4, W), np.float32); A[2:2 + h, 4:4 + wc] = crop[:h]
    An = _norm(A)
    best = -1.0
    base = 4 + (wc - wt) // 2
    for dy in range(-2, 3):
        for dx in range(-3, 4):
            x0 = base + dx; y0 = 2 + dy
            if x0 < 0 or x0 + wt > W: continue
            B = np.zeros_like(A); B[y0:y0 + h, x0:x0 + wt] = tmpl[:h]
            s = float((An * _norm(B)).sum())
            if s > best: best = s
    return best

def classify(crop, templates):
    best = (-2.0, None); second = -2.0
    for lab, ts in templates.items():
        s = max(score(crop, t) for t in ts)
        if s > best[0]:
            if best[1] is not None: second = max(second, best[0])
            best = (s, lab)
        elif s > second:
            second = s
    return best[1], best[0], second

def parse(digits):
    """digit string -> list of numbers using the grammar observed in the data"""
    out = []; i = 0
    while i < len(digits):
        d = digits[i]
        nx = digits[i + 1] if i + 1 < len(digits) else ''
        if d == '1' and nx in ('3', '9'):
            out.append(int(d + nx)); i += 2
        elif d == '2' and nx in ('0', '3', '4'):
            out.append(int(d + nx)); i += 2
        else:
            out.append(int(d)); i += 1
    return out

def read_line(g, a, b, templates, minscore=0.0):
    digs = []; scores = []
    for x0, x1, crop in runs(g, a, b):
        lab, s, s2 = classify(crop, templates)
        digs.append(lab); scores.append((s, s2))
    return ''.join(digs), scores

# ---- fast classifier: tight ink box resized to a fixed grid, cosine nearest template ----
GW, GH = 16, 24
def _vec(crop):
    bw = crop > THR
    ys = np.where(bw.any(axis=1))[0]; xs = np.where(bw.any(axis=0))[0]
    if len(ys) == 0 or len(xs) == 0: return None, 0, 0
    c = crop[ys[0]:ys[-1] + 1, xs[0]:xs[-1] + 1]
    w = xs[-1] - xs[0] + 1; h = ys[-1] - ys[0] + 1
    gw = GW * 2 if w >= 32 else GW
    v = cv2.resize(c, (gw, GH), interpolation=cv2.INTER_AREA).astype(np.float32).ravel()
    v = v - v.mean(); n = np.linalg.norm(v)
    return (v / n if n else v), w, h

def build_fast(templates):
    F = {}
    for lab, ts in templates.items():
        for t in ts:
            v, w, h = _vec(t)
            F.setdefault(len(v), []).append((lab, v, w, h))
    return {k: (np.stack([x[1] for x in L]), [x[0] for x in L], np.array([x[2] for x in L])) for k, L in F.items()}

def classify_fast(crop, FT):
    v, w, h = _vec(crop)
    if v is None: return '?', 0.0, 0.0, w, h
    if len(v) not in FT: return '?', 0.0, 0.0, w, h
    M, labs, ws = FT[len(v)]
    s = M @ v
    s = s - 0.004 * np.abs(ws - w)          # small width penalty
    order = np.argsort(-s)
    best = order[0]; bl = labs[best]
    sec = next((s[j] for j in order[1:] if labs[j] != bl), -1.0)
    return bl, float(s[best]), float(sec), w, h

def read_line_fast(g, a, b, FT):
    digs = []; sc = []
    for x0, x1, crop in runs(g, a, b):
        lab, s, s2, w, h = classify_fast(crop, FT)
        digs.append(lab); sc.append((s, s2, x0, w, h))
    return ''.join(digs), sc
