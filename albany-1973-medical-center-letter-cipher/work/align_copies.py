"""Register every available copy of the Albany letter to two common frames.

LETTER frame: the hand-printed letter, in the coordinates of Dave Oranchak's 2017 photo of Lafferty p.427
              (img/sources/lafferty-p427-photo-oranchak-2017.jpg), crop (120,1220)-(2120,3200), scale 0.6.
CIPHER frame: the three cipher lines, in the coordinates of the 2017 close-up photo (img/albany-cipher-closeup.jpg),
              scale 0.4 (so the glyph boxes of work/glyph_boxes.py map by a plain scale).

Method per copy: SIFT + RANSAC homography to the reference, then a smooth local correction from block matching
(NCC of blurred ink maps, 96-px blocks, outlier rejection, Gaussian-weighted interpolation with a wide kernel so
that only page-scale warps are absorbed, not the shape of single letters).
Outputs: results/aligned/<frame>_<id>.png (8-bit, lossless), results/aligned/meta.json (homographies, block
statistics), <frame>_<id>_field8.npy (displacement field at 1/8 resolution) and <frame>_<id>_blocks.npy (block matches)."""
import os, sys, json
import numpy as np, cv2

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, "..")
OUT = os.path.join(ROOT, "results", "aligned"); os.makedirs(OUT, exist_ok=True)
I = lambda p: os.path.join(ROOT, "img", p)

# id: (path, label, lineage, frames)
SOURCES = {
    "LAF_P": (I("sources/lafferty-p427-photo-oranchak-2017.jpg"), "Lafferty p.427, Oranchak photo 2017 (full page)", "Lafferty", ("letter", "cipher", "envelope")),
    "LAF_C": (I("albany-cipher-closeup.jpg"), "Lafferty p.427, Oranchak close-up photo 2017", "Lafferty", ("cipher",)),
    "LAF_K": (I("sources/lafferty-p427-scan-2017.png"), "Lafferty p.427, 300-dpi bilevel scan (Jan 2017)", "Lafferty", ("letter", "cipher", "envelope")),
    "LAF_S": (I("Albany-Zodiac.png"), "Schmeh 2018 (Albany-Zodiac.png)", "Lafferty", ("letter", "cipher")),
    "LAF_M": (I("Zodiac-Albany-message.png"), "Schmeh 2018 cipher crop (Zodiac-Albany-message.png)", "Lafferty", ("cipher",)),
    "VOI_13": (I("dl_albany13.jpg"), "Voigt copy, morf13 2010 (albany13.jpg)", "Voigt", ("letter", "cipher")),
    "VOI_ZKF": (I("dl_23_ab_-_Zodiac_Albany_letter_August_1_1973.jpg"), "Voigt copy, zodiackillerfacts gallery", "Voigt", ("letter", "cipher")),
    "VOI_S14": (I("Zodiac-Copy-Albany.jpeg"), "Voigt copy, Schmeh 2014 (Zodiac-Copy-Albany.jpeg)", "Voigt", ("letter", "cipher")),
    "GRI": (I("albany-letter.png"), "Grinell 2017 cleaned version (albany-letter.png)", "Grinell", ("letter", "cipher")),
    "VOI_E12": (I("dl_albany12.jpg"), "Voigt envelope, morf13 2010 (albany12.jpg)", "Voigt", ("envelope",)),
    "VOI_EZKF": (I("dl_23_a_-_Zodiac_Albany_letter_envelope_August_1_1973.jpg"), "Voigt envelope, zodiackillerfacts gallery", "Voigt", ("envelope",)),
    "GRI_E": (I("sources/grinell-envelope.png"), "Grinell envelope (zodiacciphers.com)", "Grinell", ("envelope",)),
}
FRAMES = {
    "letter": dict(ref="LAF_P", x0=120, y0=1220, x1=2120, y1=3200, s=0.6),
    "cipher": dict(ref="LAF_C", x0=0, y0=0, x1=4537, y1=1298, s=0.4),
    "envelope": dict(ref="LAF_P", x0=150, y0=150, x1=2100, y1=1120, s=0.6),
}
# block-matching passes per frame: (block size, search radius, smoothing sigma), in frame pixels
PASSES = {"letter": [(160, 30, 220.0), (96, 12, 110.0)], "cipher": [(200, 45, 260.0), (110, 14, 150.0)],
          "envelope": [(240, 70, 320.0), (160, 30, 220.0), (96, 12, 110.0)]}
# region of interest in LAF_P coordinates used to seed matching for the cipher frame
CIPHER_IN_P = (200, 2740, 1760, 3170)

def gray(path):
    im = cv2.imread(path, cv2.IMREAD_UNCHANGED)
    if im.ndim == 3:
        if im.shape[2] == 4:
            a = im[..., 3:4].astype(np.float32) / 255.0
            im = (im[..., :3].astype(np.float32) * a + 255 * (1 - a)).astype(np.uint8)
        im = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY)
    return im

def frame_matrix(f):
    F = FRAMES[f]; s = F["s"]
    return np.array([[s, 0, -F["x0"] * s], [0, s, -F["y0"] * s], [0, 0, 1]], np.float64), (round((F["x1"] - F["x0"]) * s), round((F["y1"] - F["y0"]) * s))

SIFT = cv2.SIFT_create(nfeatures=30000)
def feats(im, scale, mask=None, blur=1.0):
    s = cv2.resize(im, None, fx=scale, fy=scale, interpolation=cv2.INTER_AREA) if scale < 1 else (
        cv2.resize(im, None, fx=scale, fy=scale, interpolation=cv2.INTER_CUBIC) if scale > 1 else im)
    s = cv2.GaussianBlur(s, (0, 0), blur)
    m = None
    if mask is not None:
        m = cv2.resize(mask, (s.shape[1], s.shape[0]), interpolation=cv2.INTER_NEAREST)
    k, d = SIFT.detectAndCompute(s, m)
    return np.float32([p.pt for p in k]) / scale, d

def homography(src, ref, s_src, s_ref, mask_src=None, mask_ref=None, thr=6.0):
    a, da = feats(src, s_src, mask_src); b, db = feats(ref, s_ref, mask_ref)
    m = cv2.BFMatcher().knnMatch(da, db, k=2)
    good = [x for x, y in m if x.distance < 0.8 * y.distance]
    A = np.float32([a[g.queryIdx] for g in good]); B = np.float32([b[g.trainIdx] for g in good])
    H, inl = cv2.findHomography(A, B, cv2.USAC_MAGSAC, thr, maxIters=20000, confidence=0.9999)
    return H, int(inl.sum()), len(good)

def ink(img, sigma_bg=None):
    """Contrast-normalised ink map in [0,1] (1 = darkest ink). Background from a wide closing + blur."""
    g = img.astype(np.float32)
    k = max(15, int(min(g.shape) * 0.03) | 1) if sigma_bg is None else sigma_bg
    bg = cv2.morphologyEx(g, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (k, k)))
    bg = cv2.GaussianBlur(bg, (0, 0), k / 2)
    r = np.clip(g / np.maximum(bg, 1), 0, 1.2)
    lo = np.percentile(r, 1.0)
    return np.clip((1 - r) / max(1 - lo, 1e-3), 0, 1)

def block_field(ref_ink, src_ink, valid, B=96, step=40, R=18, smooth=110.0):
    """Per-block displacement (src -> ref) by NCC template matching, then a smooth field."""
    H, W = ref_ink.shape
    a = cv2.GaussianBlur(ref_ink, (0, 0), 2.0); b = cv2.GaussianBlur(src_ink, (0, 0), 2.0)
    pts = []
    for y in range(B // 2 + R, H - B // 2 - R, step):
        for x in range(B // 2 + R, W - B // 2 - R, step):
            t = a[y - B // 2:y + B // 2, x - B // 2:x + B // 2]
            if t.mean() < 0.03 or t.std() < 0.08 or not valid[y, x]: continue
            sw = b[y - B // 2 - R:y + B // 2 + R, x - B // 2 - R:x + B // 2 + R]
            r = cv2.matchTemplate(sw, t, cv2.TM_CCOEFF_NORMED)
            _, mv, _, ml = cv2.minMaxLoc(r)
            if mv < 0.45: continue
            dx, dy = ml[0] - R, ml[1] - R
            # sub-pixel parabola
            if 0 < ml[0] < r.shape[1] - 1:
                l, c, rr = r[ml[1], ml[0] - 1], r[ml[1], ml[0]], r[ml[1], ml[0] + 1]
                dx += 0.5 * (l - rr) / (l - 2 * c + rr + 1e-9)
            if 0 < ml[1] < r.shape[0] - 1:
                u, c, d = r[ml[1] - 1, ml[0]], r[ml[1], ml[0]], r[ml[1] + 1, ml[0]]
                dy += 0.5 * (u - d) / (u - 2 * c + d + 1e-9)
            if abs(dx) >= R - 0.5 or abs(dy) >= R - 0.5: continue
            pts.append((x, y, dx, dy, mv))
    P = np.array(pts, np.float64)
    if len(P) < 6:
        return np.zeros((H, W), np.float32), np.zeros((H, W), np.float32), P, np.zeros(0)
    # outlier rejection against a robust local median
    keep = np.ones(len(P), bool)
    for _ in range(2):
        for i in range(len(P)):
            d2 = (P[:, 0] - P[i, 0]) ** 2 + (P[:, 1] - P[i, 1]) ** 2
            nb = (d2 < (3 * step) ** 2) & keep
            if nb.sum() >= 4:
                med = np.median(P[nb, 2:4], axis=0)
                keep[i] = np.hypot(*(P[i, 2:4] - med)) < 4.0
    Q = P[keep]
    # Gaussian-weighted interpolation (normalised convolution) on a coarse grid, then resize
    g = 8
    gy, gx = np.mgrid[0:H:g, 0:W:g]
    num_x = np.zeros(gx.shape); num_y = np.zeros(gx.shape); den = np.zeros(gx.shape)
    for x, y, dx, dy, w in Q:
        wt = w * np.exp(-((gx - x) ** 2 + (gy - y) ** 2) / (2 * smooth ** 2))
        num_x += wt * dx; num_y += wt * dy; den += wt
    fx = (num_x / np.maximum(den, 1e-9)).astype(np.float32); fy = (num_y / np.maximum(den, 1e-9)).astype(np.float32)
    fx = cv2.resize(fx, (W, H), interpolation=cv2.INTER_LINEAR); fy = cv2.resize(fy, (W, H), interpolation=cv2.INTER_LINEAR)
    # residual of each kept block against the smooth field (local shape mismatch indicator)
    res = np.array([np.hypot(dx - fx[int(y), int(x)], dy - fy[int(y), int(x)]) for x, y, dx, dy, w in Q])
    return fx, fy, Q, res

def warp(img, M, size, fx=None, fy=None, border=255):
    out = cv2.warpPerspective(img, M, size, flags=cv2.INTER_CUBIC if img.shape[1] < size[0] else cv2.INTER_AREA,
                              borderMode=cv2.BORDER_CONSTANT, borderValue=border)
    if fx is None: return out
    W, H = size
    mx, my = np.meshgrid(np.arange(W, dtype=np.float32), np.arange(H, dtype=np.float32))
    return cv2.remap(out, mx + fx, my + fy, cv2.INTER_CUBIC, borderMode=cv2.BORDER_CONSTANT, borderValue=border)

def main():
    imgs = {k: gray(v[0]) for k, v in SOURCES.items()}
    P = imgs["LAF_P"]; C = imgs["LAF_C"]
    meta = {"frames": FRAMES, "sources": {k: dict(path=os.path.relpath(v[0], ROOT), label=v[1], lineage=v[2]) for k, v in SOURCES.items()}, "reg": {}}
    # masks in P: letter box and cipher box
    mP = np.zeros_like(P); mP[1200:3250, 100:2150] = 255
    mPe = np.zeros_like(P); mPe[120:1150, 120:2130] = 255
    Hcache = {}
    mPc = np.zeros_like(P); x0, y0, x1, y1 = CIPHER_IN_P; mPc[y0:y1, x0:x1] = 255
    # homography P -> C (cipher frame reference)
    H_PC, inl, ng = homography(P, C, 1.0, 0.35, mask_src=mPc)
    meta["reg"]["P_to_C"] = dict(H=H_PC.tolist(), inliers=inl, matches=ng)
    print("P->C", inl, ng)
    for f in FRAMES:
        Fm, size = frame_matrix(f)
        ref_id = FRAMES[f]["ref"]
        warped = {}
        for k, (path, label, lin, frs) in SOURCES.items():
            if f not in frs: continue
            im = imgs[k]
            if k == "LAF_P": H = np.eye(3); inl = ng = -1
            elif k == "LAF_C": H = np.linalg.inv(H_PC); inl = ng = -1
            elif k == "LAF_M":
                H_MC, inl, ng = homography(im, C, 2.0, 0.35); H = np.linalg.inv(H_PC) @ H_MC
            else:
                sc = 0.45 if im.shape[1] > 2000 else (1.0 if im.shape[1] > 900 else 1.5)
                key = (k, "env" if (f == "envelope" and k != "LAF_K") else "let")
                if key not in Hcache:
                    Hcache[key] = homography(im, P, sc, 0.5, mask_ref=mPe if f == "envelope" else mP)
                H, inl, ng = Hcache[key]
                if f == "envelope" and k == "LAF_K":
                    # the photo LAF_P is curved near the top of the page: refine the letter homography with a
                    # second one fitted on the envelope area only (both images already roughly superposed)
                    Kw = cv2.warpPerspective(im, H, (P.shape[1], P.shape[0]), borderValue=255)
                    H2, inl, ng = homography(Kw, P, 0.4, 0.4, mask_src=mPe, mask_ref=mPe, thr=8.0)
                    H = H2 @ H
            M = Fm @ (H_PC @ H if f == "cipher" else H)
            warped[k] = (warp(im, M, size), M, inl, ng)
            print(f, k, "homography inliers", inl, "/", ng)
        ref = warped[ref_id][0]
        ref_ink = ink(ref)
        valid = cv2.erode((ref < 250).astype(np.uint8) | 1, None).astype(bool)
        for k, (w, M, inl, ng) in warped.items():
            entry = dict(M=np.asarray(M).tolist(), inliers=inl, matches=ng)
            if k == ref_id:
                out = w; entry.update(blocks=0, field_max=0.0)
            else:
                src = imgs[k]
                Wd, Hd = w.shape[1], w.shape[0]
                mx, my = np.meshgrid(np.arange(Wd, dtype=np.float32), np.arange(Hd, dtype=np.float32))
                FX = np.zeros((Hd, Wd), np.float32); FY = np.zeros((Hd, Wd), np.float32)
                passes = PASSES[f]
                for (B, R, sm) in passes:
                    cur = warp(src, M, (Wd, Hd), FX, FY)
                    fx, fy, Q, res = block_field(ref_ink, ink(cur), valid, B=B, step=max(24, B // 2 - 8), R=R, smooth=sm)
                    # compose: new(x) = old(x + f(x)) + f(x)
                    FX2 = cv2.remap(FX, mx + fx, my + fy, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE) + fx
                    FY2 = cv2.remap(FY, mx + fx, my + fy, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE) + fy
                    FX, FY = FX2, FY2
                fx, fy = FX, FY
                out = warp(src, M, (Wd, Hd), fx, fy)
                entry.update(blocks=int(len(Q)), field_max=float(np.hypot(fx, fy).max()),
                             field_mean=float(np.hypot(fx, fy).mean()),
                             block_resid_median=float(np.median(res)) if len(res) else None,
                             block_resid_p90=float(np.percentile(res, 90)) if len(res) else None,
                             block_ncc_median=float(np.median(Q[:, 4])) if len(Q) else None)
                # the field is smooth (sigma >= 110 px), so 1/8 resolution keeps it (resize back with INTER_LINEAR)
                sub = lambda a: cv2.resize(a, (max(1, Wd // 8), max(1, Hd // 8)), interpolation=cv2.INTER_AREA)
                np.save(os.path.join(OUT, f"{f}_{k}_field8.npy"), np.stack([sub(fx), sub(fy)]).astype(np.float16))
                np.save(os.path.join(OUT, f"{f}_{k}_blocks.npy"), Q)
            cv2.imwrite(os.path.join(OUT, f"{f}_{k}.png"), out)
            meta["reg"][f"{f}_{k}"] = entry
            print(f, k, {a: b for a, b in entry.items() if a != "M"})
    json.dump(meta, open(os.path.join(OUT, "meta.json"), "w"), indent=1)

if __name__ == "__main__":
    main()
