"""Cipher 39 "Unknown location": four Mandelbrot-set views whose centre coordinates are partly hidden by '?'.
Locate each view, read off the hidden characters, and they spell e = 2.7182818284590452354; the password is "e".

Method. Each 444x444 tile (src/cp4space/full/39_mandelbrots.png) is coloured (k,k,127) outside the set and
pure white inside it; the red cross marks the centre and the label gives the visible digits:
  1: -??0000 + 0.0000i  (10000 px/unit)    2: -0.???0 + 0.????i (10000)
  3:  0.???? + 0.00??i  (100000 px/unit)   4: -1.3??? - 0.0???i (10000)
The white (interior) mask is matched against escape-time renders (numba) by FFT cross-correlation over every
centre allowed by the visible digits, then refined. A scale fit shows the tiles are really 1.045 x the stated
pixels-per-unit (about 10450 px/unit) with the centre near pixel (221.5, 221.5); the match is then exact up to
boundary noise. The fitted centres agree to within about 1 pixel (= 1 unit of the last label digit) with:
  1: -2.0000 + 0.0000i  (the white antenna starts exactly at the cross)
  2: -0.7180 + 0.2818i    3: 0.2845 + 0.0090i    4: -1.3452 - 0.0354i
Hidden characters in order: "2." 718 2818 2845 90 452 354 -> 2.7182818284590452354 = e (to 19 decimals).
The title/remark ("determine the password to a reasonable degree of accuracy") means the password is the
number itself: "e" (accepted by the oracle; the digit string 2.7182818284590452354 was rejected).
Writes results/39_plain.txt and img/39_matches.png (tile | render pairs, half size).
"""
import os
import numpy as np, numba
from PIL import Image
from scipy.signal import fftconvolve

B = os.path.dirname(os.path.abspath(__file__)) + '/..'
A = np.array(Image.open(B + '/src/cp4space/full/39_mandelbrots.png').convert('RGB')).astype(int)
ORIG = {1: (15, 14), 2: (489, 14), 3: (15, 488), 4: (489, 488)}  # tile top-left (x, y)
CX = 221.5      # centre pixel (row and column) of the 444-px tile
SF = 1.045      # fitted true/stated pixels-per-unit ratio (see fit_scale below)


@numba.njit(parallel=True, cache=True)
def interior(re_left, im_top, scale, w, h, maxit):
    out = np.zeros((h, w), np.bool_)
    for r in numba.prange(h):
        ci = im_top - r/scale
        for c in range(w):
            cr = re_left + c/scale
            q = (cr-0.25)**2 + ci*ci
            if q*(q+(cr-0.25)) <= 0.25*ci*ci or (cr+1)**2 + ci*ci <= 0.0625:
                out[r, c] = True
                continue
            zr = 0.0; zi = 0.0; k = 0
            while k < maxit:
                zr2 = zr*zr; zi2 = zi*zi
                if zr2 + zi2 > 4.0:
                    break
                zi = 2*zr*zi + ci; zr = zr2 - zi2 + cr; k += 1
            out[r, c] = k == maxit
    return out


def masks(k):
    x0, y0 = ORIG[k]
    t = A[y0:y0+444, x0:x0+444]
    white = (t[:, :, 0] == 255) & (t[:, :, 1] == 255) & (t[:, :, 2] == 255)
    blue = (t[:, :, 2] == 127) & (t[:, :, 0] == t[:, :, 1]) & (t[:, :, 0] < 255)   # excludes label text and cross
    return t, white, blue


def render(re0, im0, scale, maxit=2000, cx=CX):
    return interior(re0 - cx/scale, im0 + cx/scale, scale, 444, 444, maxit)


def err(k, re0, im0, scale, maxit=2000, cx=CX):
    _, W, Bl = masks(k)
    M = render(re0, im0, scale, maxit, cx)
    return int((M & Bl).sum() + (~M & W).sum())


def search(k, scale, lo, hi, ilo, ihi, maxit=1000, blk=2000):
    """FFT correlation of the tile's interior mask over all centres in [lo,hi]x[ilo,ihi]"""
    _, W, Bl = masks(k)
    T = np.zeros((444, 444)); T[W] = 1; T[Bl] = -1
    TT = T[::-1, ::-1].copy()
    w = int((hi-lo)*scale) + 1; h = int((ihi-ilo)*scale) + 1
    best = (-1e18, 0, 0)
    for bi in range(0, h, blk):
        for bj in range(0, w, blk):
            hh = min(blk, h-bi); ww = min(blk, w-bj)
            M = interior(lo + bj/scale - CX/scale, ihi - bi/scale + CX/scale, scale, ww+443, hh+443, maxit)
            if not M.any():
                continue
            corr = fftconvolve(M.astype(float), TT, mode='valid')
            i, j = np.unravel_index(np.argmax(corr), corr.shape)
            if corr[i, j] > best[0]:
                best = (corr[i, j], lo + (bj+j)/scale, ihi - (bi+i)/scale)
    return best


def refine(k, re0, im0, nom, step_px=0.25, rad_px=3):
    sc = nom*SF
    cand = [(err(k, re0+dx/sc, im0+dy/sc, sc), re0+dx/sc, im0+dy/sc)
            for dx in np.arange(-rad_px, rad_px+1e-9, step_px) for dy in np.arange(-rad_px, rad_px+1e-9, step_px)]
    return min(cand)


def fit_scale(k, re0, im0, nom):
    """error vs scale factor (shift re-optimised), to show the 1.045 factor"""
    out = []
    for sf in (1.00, 1.02, 1.03, 1.04, 1.045, 1.05, 1.06):
        sc = nom*sf
        e = min(err(k, re0+dx/nom, im0+dy/nom, sc, 1000) for dx in np.arange(-4, 4.1, 1) for dy in np.arange(-4, 4.1, 1))
        out.append((sf, e))
    return out


if __name__ == '__main__':
    # tile 1: only the integer part is hidden; candidates -1.0000 and -2.0000 (|c|>2 is empty)
    # (pixel row 222 is the real axis here: the white antenna is a 1-pixel line in that row)
    e1 = {c: err(1, c, 0.0, 10000*SF, cx=222.0) for c in (-1.0, -2.0)}
    print('tile 1 errors', e1)
    print('tile 4 scale fit', fit_scale(4, -1.3451, -0.0354, 10000))
    found = {1: (-2.0, 0.0)}
    for k, nom, box in ((2, 10000, (-1.0, 0.0, 0.0, 1.0)), (3, 100000, (0.2, 0.5, 0.0, 0.0102)), (4, 10000, (-1.4, -1.3, -0.1, 0.0))):
        s, re0, im0 = search(k, nom*SF, *box)
        e, re1, im1 = refine(k, re0, im0, nom)
        found[k] = (re1, im1)
        print('tile %d coarse %.6f %+.6fi  refined %.6f %+.6fi  mismatched pixels %d' % (k, re0, im0, re1, im1, e))
    # The fit fixes each centre only to about +-1 pixel (the true centre pixel convention is not known exactly),
    # i.e. +-1 in the last label digit; compare the fit with the reading that continues the digits of e.
    E = '2.7182818284590452354'          # e rounded to 19 decimals (true e = 2.71828182845904523536...)
    ecent = {2: (-0.7180, 0.2818), 3: (0.2845, 0.0090), 4: (-1.3452, -0.0354)}   # centres read from E's digits
    rows = []
    for k in (2, 3, 4):
        nom = 100000 if k == 3 else 10000
        sc = nom*SF
        dpx = ((found[k][0]-ecent[k][0])*sc, (found[k][1]-ecent[k][1])*sc)
        rows.append('tile %d fit %.6f %+.6fi; e-reading %.4f %+.4fi is %.2f px, %.2f px away; its mismatch %d vs best %d'
                    % (k, found[k][0], found[k][1], ecent[k][0], ecent[k][1], dpx[0], dpx[1],
                       err(k, ecent[k][0], ecent[k][1], sc), err(k, found[k][0], found[k][1], sc)))
        print(rows[-1])
    hidden = ['2.', '718', '2818', '2845', '90', '452', '354']
    assert ''.join(hidden) == E
    print('hidden characters', hidden, '->', E, '= e')
    open(B + '/results/39_plain.txt', 'w').write(
        'Cipher 39 Unknown location\n'
        'tile 1: -2.0000 + 0.0000i (antenna tip)\ntile 2: -0.7180 + 0.2818i\ntile 3: 0.2845 + 0.0090i\ntile 4: -1.3452 - 0.0354i\n'
        + '\n'.join(rows) +
        '\nhidden characters: ' + ' '.join(hidden) + ' -> ' + E + ' = e (2.71828182845904523536..., rounded)\n'
        'PASSWORD: e\n')
    # comparison picture: each tile beside its render (half size)
    pairs = []
    for k in (1, 2, 3, 4):
        t, _, _ = masks(k)
        nom = 100000 if k == 3 else 10000
        M = render(found[k][0], found[k][1], nom*SF, cx=222.0 if k == 1 else CX)
        if k == 1:
            M = M | np.roll(M, 1, 0)   # thicken the 1-px antenna so it survives the half-size picture
        rimg = np.zeros((444, 444, 3), np.uint8); rimg[:] = (0, 0, 127); rimg[M] = 255
        pairs.append(np.hstack([t.astype(np.uint8), np.full((444, 6, 3), 255, np.uint8), rimg]))
    pic = np.vstack([np.vstack([p, np.full((6, p.shape[1], 3), 255, np.uint8)]) for p in pairs])
    Image.fromarray(pic).resize((pic.shape[1]//2, pic.shape[0]//2), Image.LANCZOS).save(B + '/img/39_matches.png', optimize=True)
