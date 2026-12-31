"""Find handwritten text rows on a scanned journal page and save enhanced crops.
usage: strips.py IMG OUTPREFIX [mode=color|gray] [x0 x1]   -> prints row bands, saves OUTPREFIX_rNN.png (one per row pair)
"""
import sys, numpy as np
from PIL import Image, ImageOps

def inkmask(a, mode):
    r, g, b = [a[..., k].astype(int) for k in range(3)]
    mx, mn = np.maximum(np.maximum(r, g), b), np.minimum(np.minimum(r, g), b)
    if mode == 'color':
        return (mx - mn > 45) & (mn < 235)
    gray = (r + g + b) / 3
    return (gray < 215) & (mx - mn < 40)

def bands(mask, minh=4, gap=3):
    prof = mask.sum(1)
    on = prof > max(3, 0.004 * mask.shape[1])
    out = []; y = 0; n = len(on)
    while y < n:
        if on[y]:
            y0 = y
            while y < n and (on[y] or on[min(n - 1, y + 1)] or on[min(n - 1, y + 2)]):
                y += 1
            if y - y0 >= minh: out.append((y0, y))
        y += 1
    return out

def enhance(im, mode):
    if mode == 'color':
        a = np.asarray(im.convert('RGB')).astype(int)
        r, g, b = a[..., 0], a[..., 1], a[..., 2]
        sat = np.maximum(np.maximum(r, g), b) - np.minimum(np.minimum(r, g), b)
        v = 255 - np.clip(sat * 2.2, 0, 255)          # ink dark, gray watermark faint
        wm = (sat < 25) & (((r + g + b) / 3) < 200)
        v = np.where(wm, 255 - (255 - ((r + g + b) / 3)) * 0.35, v)
        return Image.fromarray(v.astype('uint8'))
    g = ImageOps.grayscale(im)
    return ImageOps.autocontrast(g, cutoff=1)

if __name__ == '__main__':
    img, pref = sys.argv[1], sys.argv[2]
    mode = sys.argv[3] if len(sys.argv) > 3 else 'color'
    im = Image.open(img).convert('RGB')
    if len(sys.argv) > 5:
        x0, x1 = int(sys.argv[4]), int(sys.argv[5])
    else:
        x0, x1 = 60, im.width - 10
    a = np.asarray(im)[:, x0:x1]
    bs = bands(inkmask(a, mode))
    print(bs)
