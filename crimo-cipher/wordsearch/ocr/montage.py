"""Montage of raw cell crops (from the photo, not cleaned) with captions."""
import pickle, cv2, numpy as np
from extract import SCRATCH
import seg

_G = None
_IM = {}


def grids():
    global _G
    if _G is None:
        _G = {(g['k'], g['puzzle']): g for g in pickle.load(open(SCRATCH + '/cells.pkl', 'rb'))}
    return _G


def raw_crop(key, scale=3, ctx=0.5):
    k, pz, r, c = key
    g = grids()[(k, pz)]
    if k not in _IM:
        _IM[k] = cv2.imread(seg.WS + '/img-%03d.jpg' % k)
    im = _IM[k]
    cx, cy = g['infos'][(r, c)]['center']
    p = g['pitch']
    h = int(p * ctx) + 2
    cr = im[max(0, int(cy) - h):int(cy) + h, max(0, int(cx) - h):int(cx) + h]
    cr = cv2.resize(cr, (2 * h * scale, 2 * h * scale), interpolation=cv2.INTER_CUBIC)
    return cr


def montage(items, path, cols=12, cell=110, ctx=0.5):
    """items: list of (key, caption)."""
    rows = (len(items) + cols - 1) // cols
    out = np.full((rows * (cell + 22), cols * cell, 3), 255, np.uint8)
    for i, (key, cap) in enumerate(items):
        cr = raw_crop(key, ctx=ctx)
        cr = cv2.resize(cr, (cell - 6, cell - 6))
        y = (i // cols) * (cell + 22); x = (i % cols) * cell
        out[y:y + cell - 6, x + 3:x + cell - 3] = cr
        cv2.putText(out, cap, (x + 2, y + cell + 12), cv2.FONT_HERSHEY_SIMPLEX, 0.42, (0, 0, 200), 1)
    cv2.imwrite(path, out)
