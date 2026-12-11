"""OCR helpers for OP's earlier r/Weird video (dark grey digits on a light page, 720p, blurry)."""
import cv2, numpy as np
X0, X1 = 120, 1125          # page text area (excludes left gutter / right scrollbar)
def inkmap(fr):
    g = cv2.cvtColor(fr, cv2.COLOR_BGR2GRAY).astype(np.float32)
    bg = cv2.dilate(g, np.ones((15, 15), np.uint8))           # local paper brightness
    bg = cv2.GaussianBlur(bg, (31, 31), 0)
    ink = np.clip(bg - g, 0, 255)
    ink[:, :X0] = 0; ink[:, X1:] = 0
    return ink
def bands(ink, thr=40, minh=10, maxh=22):
    prof = (ink > thr).sum(axis=1)
    on = prof > 8; out = []; s = None
    for y, v in enumerate(on):
        if v and s is None: s = y
        if not v and s is not None: out.append((s, y)); s = None
    return [(a, b) for a, b in out if a > 2 and b < ink.shape[0] - 2 and minh <= b - a <= maxh]
def words(ink, a, b, thr=40, gap=6):
    y0 = max(0, a - 2); band = ink[y0:b + 2]
    col = (band > thr).sum(axis=0) > 0
    xs = np.where(col)[0]
    if len(xs) == 0: return []
    out = []; s = xs[0]; p = xs[0]
    for x in xs[1:]:
        if x - p > gap: out.append((s, p + 1)); s = x
        p = x
    out.append((s, p + 1))
    return [(int(x0), int(x1), band[:, x0:x1]) for x0, x1 in out]
