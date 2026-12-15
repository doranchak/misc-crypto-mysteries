"""Was Lafferty's copy of the Albany letter retouched?  Difference analysis of the registered copies.

Input: results/aligned/* from work/align_copies.py.
All comparisons are made at MATCHED RESOLUTION: every copy is first resampled down to the native sampling of the
Voigt scan (the coarsest source) and back, then blurred by half a Voigt pixel, then contrast-normalised to an
ink map in [0,1] (work/align_copies.ink).  Ink masks use one threshold for all copies.

Outputs
  results/retouch_metrics.json   all numbers used in the report
  results/retouch_summary.txt    human-readable summary
  results/viewer/*.jpg           aligned images for the interactive viewer (grey JPEG)
  img/retouch/*.png              figures"""
import os, sys, json, itertools
import numpy as np, cv2
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, "..")
sys.path.insert(0, HERE)
from glyph_boxes import BOXES
from transcription import MINE, FBI, DESC
from align_copies import ink, SOURCES, FRAMES

AL = os.path.join(ROOT, "results", "aligned")
FIG = os.path.join(ROOT, "img", "retouch"); os.makedirs(FIG, exist_ok=True)
VIEW = os.path.join(ROOT, "results", "viewer"); os.makedirs(VIEW, exist_ok=True)
meta = json.load(open(os.path.join(AL, "meta.json")))
RNG = np.random.default_rng(1973)
CS = FRAMES["cipher"]["s"]          # glyph boxes (close-up px) -> cipher frame px
THR = 0.45                          # ink threshold, same for every copy
OUTJ = {}

def load(frame, k): return cv2.imread(os.path.join(AL, f"{frame}_{k}.png"), 0)

def save_jpg(path, im, q=84):
    cv2.imwrite(path, im, [cv2.IMWRITE_JPEG_QUALITY, q, cv2.IMWRITE_JPEG_OPTIMIZE, 1])

def frame_px_per_src_px(frame, k):
    M = np.array(meta["reg"][f"{frame}_{k}"]["M"]); return float(np.sqrt(abs(np.linalg.det(M[:2, :2]))))

VOI_NATIVE = {"letter": frame_px_per_src_px("letter", "VOI_13"), "cipher": frame_px_per_src_px("cipher", "VOI_13"),
              "envelope": frame_px_per_src_px("envelope", "VOI_E12")}

def matched(img, frame):
    f = VOI_NATIVE[frame]; h, w = img.shape
    small = cv2.resize(img, (max(1, round(w / f)), max(1, round(h / f))), interpolation=cv2.INTER_AREA)
    back = cv2.resize(small, (w, h), interpolation=cv2.INTER_CUBIC)
    return cv2.GaussianBlur(back.astype(np.float32), (0, 0), 0.5 * f)

def ink_m(frame, k):
    g = matched(load(frame, k), frame)
    return ink(g, sigma_bg=31 if frame != "cipher" else 25)

def clean_mask(m, amin):
    n, lab, st, _ = cv2.connectedComponentsWithStats(m.astype(np.uint8), 8)
    keep = np.zeros(n, bool); keep[1:] = st[1:, cv2.CC_STAT_AREA] >= amin
    return keep[lab]

def thin(mask):
    """Zhang-Suen thinning (numpy)."""
    img = np.pad(mask.astype(np.uint8), 1)
    while True:
        changed = False
        for step in (0, 1):
            P = img
            p2, p3, p4, p5 = P[:-2, 1:-1], P[:-2, 2:], P[1:-1, 2:], P[2:, 2:]
            p6, p7, p8, p9 = P[2:, 1:-1], P[2:, :-2], P[1:-1, :-2], P[:-2, :-2]
            c = P[1:-1, 1:-1]
            B = p2.astype(int) + p3 + p4 + p5 + p6 + p7 + p8 + p9
            seq = [p2, p3, p4, p5, p6, p7, p8, p9, p2]
            A = sum(((seq[i] == 0) & (seq[i + 1] == 1)).astype(int) for i in range(8))
            if step == 0: m = (c == 1) & (B >= 2) & (B <= 6) & (A == 1) & (p2 * p4 * p6 == 0) & (p4 * p6 * p8 == 0)
            else: m = (c == 1) & (B >= 2) & (B <= 6) & (A == 1) & (p2 * p4 * p8 == 0) & (p2 * p6 * p8 == 0)
            if m.any():
                img[1:-1, 1:-1][m] = 0; changed = True
        if not changed: break
    return img[1:-1, 1:-1].astype(bool)

def dist_to(mask):
    return cv2.distanceTransform((~mask).astype(np.uint8), cv2.DIST_L2, 5)

def nearest_coords(mask):
    d, lab = cv2.distanceTransformWithLabels((~mask).astype(np.uint8), cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL)
    ys, xs = np.nonzero(mask)
    # labels index the zero pixels in raster order
    zl = lab[ys, xs]
    lut = np.zeros((zl.max() + 1, 2), np.int32); lut[zl] = np.stack([ys, xs], 1)
    return d, lab, lut

def pair_metrics(iA, iB, region, amin, near=3.0):
    """Stroke-level comparison of two ink maps inside a boolean region."""
    mA = clean_mask((iA > THR) & region, amin); mB = clean_mask((iB > THR) & region, amin)
    sA = thin(mA); sB = thin(mB)
    dtA = cv2.distanceTransform(mA.astype(np.uint8), cv2.DIST_L2, 5); dtB = cv2.distanceTransform(mB.astype(np.uint8), cv2.DIST_L2, 5)
    dmB = dist_to(mB); dmA = dist_to(mA)
    dsB, _, _ = nearest_coords(sB) if sB.any() else (np.full(mA.shape, 99.0), None, None)
    dsA = dist_to(sA)
    ys, xs = np.nonzero(sA)
    both = dmB[ys, xs] <= near                      # stroke present in both copies at this point
    dev = dsB[ys, xs][both]
    out = dict(
        ink_area_A=int(mA.sum()), ink_area_B=int(mB.sum()),
        width_A=float(np.median(2 * dtA[sA])) if sA.any() else None,
        width_B=float(np.median(2 * dtB[sB])) if sB.any() else None,
        width_cv_A=float(np.std(2 * dtA[sA]) / np.mean(2 * dtA[sA])) if sA.any() else None,
        width_cv_B=float(np.std(2 * dtB[sB]) / np.mean(2 * dtB[sB])) if sB.any() else None,
        skel_len_A=int(sA.sum()), skel_len_B=int(sB.sum()),
        frac_A_skel_matched=float(both.mean()) if len(both) else None,                 # A's centreline covered by B ink
        frac_B_skel_matched=float((dmA[np.nonzero(sB)] <= near).mean()) if sB.any() else None,
        centreline_dev_median=float(np.median(dev)) if len(dev) else None,
        centreline_dev_p90=float(np.percentile(dev, 90)) if len(dev) else None,
        centreline_dev_frac_gt2=float((dev > 2.0).mean()) if len(dev) else None,
        ink_ncc=float(np.corrcoef(iA[region], iB[region])[0, 1]),
    )
    # width correlation along matched centreline points
    if sB.any() and both.sum() > 30:
        _, lab, lut = nearest_coords(sB)
        q = lut[lab[ys[both], xs[both]]]
        wA = 2 * dtA[ys[both], xs[both]]; wB = 2 * dtB[q[:, 0], q[:, 1]]
        out["width_corr"] = float(np.corrcoef(wA, wB)[0, 1])
    return out, dict(mA=mA, mB=mB, sA=sA, sB=sB, dmA=dmA, dmB=dmB)

def unmatched_components(iA, iB, mA, dmB, region, amin, near=3.0):
    """Ink of A with no B ink within `near` px; per component: area, bbox, mean B ink (faint vs absent)."""
    u = mA & (dmB > near) & region
    n, lab, st, cen = cv2.connectedComponentsWithStats(u.astype(np.uint8), 8)
    comps = []
    for i in range(1, n):
        a = st[i, cv2.CC_STAT_AREA]
        if a < amin: continue
        x, y, w, h = st[i, :4]
        sel = lab == i
        comps.append(dict(area=int(a), bbox=[int(x), int(y), int(w), int(h)], elong=float(max(w, h) / max(1, min(w, h))),
                          A_ink=float(iA[sel].mean()), B_ink=float(iB[sel].mean())))
    comps.sort(key=lambda c: -c["area"])
    return comps, float(u.sum() / max(1, mA[region].sum()))

# --------------------------------------------------------------------------------------------- regions
def rect(shape, x0, y0, x1, y1):
    m = np.zeros(shape, bool); m[y0:y1, x0:x1] = True; return m

REG = {
    "letter": {"text": (30, 15, 1150, 930)},
    "envelope": {"address": (300, 225, 790, 400), "postmark": (460, 35, 670, 205), "crosshair": (70, 30, 205, 135)},
    "cipher": {"all": (20, 20, 1800, 500)},
}
AMIN = {"letter": 10, "envelope": 10, "cipher": 24}

PAIRS = {
    "letter": [("LAF_P", "VOI_13", "Lafferty vs Voigt"), ("LAF_P", "LAF_K", "same print: photo vs scan"),
               ("VOI_13", "VOI_S14", "same scan: morf13 2010 vs Schmeh 2014"), ("GRI", "VOI_13", "Grinell cleanup vs Voigt"),
               ("GRI", "LAF_P", "Grinell cleanup vs Lafferty"), ("LAF_K", "VOI_13", "Lafferty scan vs Voigt")],
    "envelope": [("LAF_P", "VOI_E12", "Lafferty vs Voigt"), ("LAF_P", "LAF_K", "same print: photo vs scan"),
                 ("VOI_E12", "VOI_EZKF", "same scan: morf13 2010 vs ZKF gallery"), ("GRI_E", "VOI_E12", "Grinell cleanup vs Voigt")],
    "cipher": [("LAF_C", "VOI_13", "Lafferty vs Voigt"), ("LAF_C", "LAF_K", "same print: close-up vs scan"),
               ("LAF_C", "LAF_P", "same print: close-up vs full-page photo"), ("VOI_13", "VOI_S14", "same scan: morf13 2010 vs Schmeh 2014"),
               ("GRI", "VOI_13", "Grinell cleanup vs Voigt"), ("GRI", "LAF_C", "Grinell cleanup vs Lafferty")],
}

def heat_png(base, iA, iB, path, scale=1.0, region=None):
    """Difference heatmap over a faded base: red = ink in A with no ink in B within 2 px, blue = the reverse
    (the same tolerance as the default of the interactive viewer, so stroke width alone does not show)."""
    k = cv2.getStructuringElement(cv2.MORPH_RECT, (5, 5))
    a = cv2.GaussianBlur(iA, (0, 0), 1.0); bb = cv2.GaussianBlur(iB, (0, 0), 1.0)
    p_ = np.clip((a - cv2.dilate(bb, k)) * 1.5, 0, 1); n_ = np.clip((bb - cv2.dilate(a, k)) * 1.5, 0, 1)
    if region is not None: p_ = p_ * region; n_ = n_ * region
    b = cv2.cvtColor(base, cv2.COLOR_GRAY2BGR).astype(np.float32)
    b = 255 - (255 - b) * 0.35
    pos = p_[..., None]; neg = n_[..., None]
    red = np.array([40, 40, 220], np.float32); blue = np.array([210, 120, 20], np.float32)
    out = b * (1 - pos - neg) + red * pos + blue * neg
    out = np.clip(out, 0, 255).astype(np.uint8)
    if scale != 1.0: out = cv2.resize(out, None, fx=scale, fy=scale, interpolation=cv2.INTER_AREA)
    save_jpg(path, out, 80)


# --------------------------------------------------------------------------------------------- local shape test
def local_shape(iA, iB, region, amin, win=48, step=24, R=4):
    """Separate smooth geometric distortion (photocopier, page curl, registration) from changes of letter SHAPE.
    For every character-sized window the two copies are first re-registered by the best integer shift (+-R px);
    only then are A's centreline points compared with B's strokes.  Returns per-cell records and totals."""
    mA = clean_mask((iA > THR) & region, amin); mB = clean_mask((iB > THR) & region, amin)
    sA = thin(mA); sB = thin(mB)
    dmA, dmB = dist_to(mA), dist_to(mB); dsB = dist_to(sB)
    bA = cv2.GaussianBlur(iA, (0, 0), 1.5); bB = cv2.GaussianBlur(iB, (0, 0), 1.5)
    H, W = iA.shape; ys, xs = np.nonzero(region)
    y0r, y1r, x0r, x1r = ys.min(), ys.max(), xs.min(), xs.max()
    cells = []; tot = dict(n_both=0, dev_gt2=0, nA=0, A_only=0, nB=0, B_only=0)
    for cy in range(y0r + win // 2 + R, y1r - win // 2 - R, step):
        for cx in range(x0r + win // 2 + R, x1r - win // 2 - R, step):
            c0y, c0x = cy - step // 2, cx - step // 2
            coreA = sA[c0y:c0y + step, c0x:c0x + step]; coreB = sB[c0y:c0y + step, c0x:c0x + step]
            if coreA.sum() < 6 and coreB.sum() < 6: continue
            t = bA[cy - win // 2:cy + win // 2, cx - win // 2:cx + win // 2]
            sw = bB[cy - win // 2 - R:cy + win // 2 + R, cx - win // 2 - R:cx + win // 2 + R]
            if t.std() < 0.05 or sw.std() < 0.05: continue
            r = cv2.matchTemplate(sw.astype(np.float32), t.astype(np.float32), cv2.TM_CCOEFF_NORMED)
            _, mv, _, ml = cv2.minMaxLoc(r); dx, dy = ml[0] - R, ml[1] - R
            ya, xa = np.nonzero(coreA); ya = ya + c0y; xa = xa + c0x
            yb, xb = np.nonzero(coreB); yb = yb + c0y; xb = xb + c0x
            # A centreline -> B (shifted by dx,dy); B centreline -> A (shifted back)
            qa_y = np.clip(ya + dy, 0, H - 1); qa_x = np.clip(xa + dx, 0, W - 1)
            near = dmB[qa_y, qa_x] <= 3; dev = dsB[qa_y, qa_x][near]
            qb_y = np.clip(yb - dy, 0, H - 1); qb_x = np.clip(xb - dx, 0, W - 1)
            bonly = dmA[qb_y, qb_x] > 3
            rec = dict(x=int(cx), y=int(cy), dx=int(dx), dy=int(dy), ncc=float(mv), nA=int(len(ya)), nB=int(len(yb)),
                       n_both=int(near.sum()), dev_gt2=int((dev > 2).sum()), A_only=int((~near).sum()), B_only=int(bonly.sum()))
            cells.append(rec)
            for k in tot: tot[k] += rec[k]
    summ = dict(cells=len(cells), dev_gt2_frac=tot["dev_gt2"] / max(1, tot["n_both"]), A_only_frac=tot["A_only"] / max(1, tot["nA"]),
                B_only_frac=tot["B_only"] / max(1, tot["nB"]), shift_rms=float(np.sqrt(np.mean([c["dx"] ** 2 + c["dy"] ** 2 for c in cells]))) if cells else None,
                cells_any_change=float(np.mean([(c["dev_gt2"] + c["A_only"] + c["B_only"]) >= 4 for c in cells])) if cells else None)
    return summ, cells

LOCAL_PAIRS = [("letter", "text", "LAF_P", "VOI_13", "Lafferty vs Voigt"), ("letter", "text", "LAF_P", "LAF_K", "same print: photo vs scan"),
               ("letter", "text", "LAF_K", "VOI_13", "Lafferty scan vs Voigt"), ("letter", "text", "GRI", "VOI_13", "Grinell cleanup vs Voigt (known retouch)"),
               ("letter", "text", "VOI_13", "VOI_S14", "same scan, two downloads"),
               ("envelope", "address", "LAF_P", "VOI_E12", "Lafferty vs Voigt"), ("envelope", "address", "LAF_P", "LAF_K", "same print: photo vs scan"),
               ("envelope", "postmark", "LAF_P", "VOI_E12", "Lafferty vs Voigt"), ("envelope", "crosshair", "LAF_P", "VOI_E12", "Lafferty vs Voigt"),
               ("cipher", "all", "LAF_C", "VOI_13", "Lafferty vs Voigt"), ("cipher", "all", "LAF_C", "LAF_K", "same print: close-up vs scan"),
               ("cipher", "all", "GRI", "VOI_13", "Grinell cleanup vs Voigt (known retouch)")]

def local_shape_all():
    out = {}; inks = {}; keep_cells = {}
    for f, rname, a, b, label in LOCAL_PAIRS:
        for k in (a, b):
            if (f, k) not in inks: inks[(f, k)] = ink_m(f, k)
        shape = inks[(f, a)].shape
        win, step = (48, 24) if f != "cipher" else (96, 48)
        summ, cells = local_shape(inks[(f, a)], inks[(f, b)], rect(shape, *REG[f][rname]), AMIN[f], win=win, step=step, R=4 if f != "cipher" else 6)
        summ["label"] = label
        out[f"{f}|{rname}|{a}|{b}"] = summ
        if (f, rname, a, b) in (("letter", "text", "LAF_P", "VOI_13"), ("letter", "text", "LAF_P", "LAF_K")):
            keep_cells[f"{a}|{b}"] = cells
    # figure: the letter windows with the largest shape change (after local re-registration), Lafferty | Voigt | overlay
    cells = keep_cells["LAF_P|VOI_13"]
    score = lambda c: c["dev_gt2"] + c["A_only"] + c["B_only"]
    top = []
    for c in sorted(cells, key=lambda c: -score(c)):
        if all(abs(c["x"] - t["x"]) > 40 or abs(c["y"] - t["y"]) > 40 for t in top): top.append(c)
        if len(top) == 24: break
    A = load("letter", "LAF_P"); V = load("letter", "VOI_13"); tiles = []
    for c in top:
        x0, y0 = c["x"] - 36, c["y"] - 36
        a = A[y0:y0 + 72, x0:x0 + 72]; v = V[y0 + c["dy"]:y0 + c["dy"] + 72, x0 + c["dx"]:x0 + c["dx"] + 72]
        if a.shape != (72, 72) or v.shape != (72, 72): continue
        cell = np.hstack([cv2.cvtColor(a, cv2.COLOR_GRAY2BGR), np.full((72, 3, 3), 255, np.uint8), cv2.cvtColor(v, cv2.COLOR_GRAY2BGR),
                          np.full((72, 3, 3), 255, np.uint8), np.dstack([a, a, v])])
        cell = cv2.resize(cell, None, fx=2, fy=2, interpolation=cv2.INTER_CUBIC)
        cell = cv2.copyMakeBorder(cell, 20, 6, 6, 6, cv2.BORDER_CONSTANT, value=(255, 255, 255))
        cv2.putText(cell, f"x{c['x']} y{c['y']}  score {score(c)}", (6, 15), cv2.FONT_HERSHEY_SIMPLEX, 0.45, (0, 0, 0), 1, cv2.LINE_AA)
        tiles.append(cell)
    per = 4
    rows = [np.hstack(tiles[i:i + per]) for i in range(0, len(tiles) - len(tiles) % per, per)]
    save_jpg(os.path.join(FIG, "top-windows.jpg"), np.vstack(rows), 84)
    out["top_windows"] = [dict(x=c["x"], y=c["y"], score=score(c), dev_gt2=c["dev_gt2"], A_only=c["A_only"], B_only=c["B_only"]) for c in top]
    # score distribution of all windows (for the same-print floor as well)
    out["window_scores"] = {k: np.percentile([score(c) for c in v], [50, 90, 99]).tolist() for k, v in keep_cells.items()}
    out["window_frac_ge8"] = {k: float(np.mean([score(c) >= 8 for c in v])) for k, v in keep_cells.items()}
    return out

# --------------------------------------------------------------------------------------------- stroke extensions
EXT_PAIRS = [("letter", "text", "LAF_P", "VOI_13"), ("letter", "text", "VOI_13", "LAF_P"),
             ("envelope", "address", "LAF_P", "VOI_E12"), ("envelope", "address", "VOI_E12", "LAF_P"),
             ("letter", "text", "LAF_P", "LAF_K"), ("letter", "text", "LAF_K", "LAF_P"),
             ("letter", "text", "GRI", "VOI_13"), ("letter", "text", "VOI_13", "GRI")]

def stroke_extensions(near=3.0, amin_ext=30):
    """Ink of copy b that copy a lacks, split into stroke EXTENSIONS (touching a stroke both copies share: a longer
    stroke, an extra hook or blob) and isolated marks (specks, dropped-out fragments).  Key '<f>|<r>|<a>|<b>' =
    'ink in b missing from a'."""
    out = {}
    cache = {}
    for f, rname, a, b in EXT_PAIRS:
        for k in (a, b):
            if (f, k) not in cache: cache[(f, k)] = ink_m(f, k)
        iA, iB = cache[(f, a)], cache[(f, b)]
        reg = rect(iA.shape, *REG[f][rname])
        mA = clean_mask((iA > THR) & reg, AMIN[f]); mB = clean_mask((iB > THR) & reg, AMIN[f])
        dA = dist_to(mA); u = mB & (dA > near); shared = mB & (dA <= near)
        n, lab, st, _ = cv2.connectedComponentsWithStats(u.astype(np.uint8), 8)
        ext, iso = [], []
        for i in range(1, n):
            if st[i, cv2.CC_STAT_AREA] < amin_ext: continue
            sel = lab == i
            touch = bool((cv2.dilate(sel.astype(np.uint8), np.ones((3, 3), np.uint8)).astype(bool) & shared).any())
            rec = dict(bbox=[int(v) for v in st[i, :4]], area=int(st[i, cv2.CC_STAT_AREA]), ink=float(iB[sel].mean()))
            (ext if touch else iso).append(rec)
        sk = int(thin(mB).sum())
        out[f"{f}|{rname}|{a}|{b}"] = dict(extensions=len(ext), ext_area=sum(e["area"] for e in ext), isolated=len(iso),
                                           ext_per_1000_skel=1000.0 * sum(e["area"] for e in ext) / max(1, sk), ext_list=ext)
    return out

def write_summary():
    J = OUTJ; L = []
    w = L.append
    w("Was Lafferty's copy of the Albany letter retouched?  (work/retouch_analysis.py)")
    w("")
    w("Registration (block-matching residual after the smooth field, frame px; median / p90):")
    for k in ("letter_LAF_K", "letter_VOI_13", "letter_GRI", "cipher_LAF_K", "cipher_VOI_13", "envelope_LAF_K", "envelope_VOI_E12"):
        r = J["registration"][k]; w(f"  {k:18s} {r['block_resid_median']:.2f} / {r['block_resid_p90']:.2f}   inliers {r['inliers']}")
    w(f"Voigt native sampling (frame px per Voigt px): " + ", ".join(f"{k} {v:.2f}" for k, v in J['voigt_native_frame_px'].items()))
    w("")
    w("Global comparison at matched resolution (centreline points >2 px from the other copy's centreline; ink NCC; width corr):")
    for f, d in J["frames"].items():
        for k, m in d.items():
            w(f"  {f:8s} {k:34s} {m['label']:40s} dev>2 {100*m['centreline_dev_frac_gt2']:5.1f}%  ncc {m['ink_ncc']:.3f}  "
              f"widths {m['width_A']:.1f}/{m['width_B']:.1f} cv {m['width_cv_A']:.2f}/{m['width_cv_B']:.2f}  wcorr {m.get('width_corr', float('nan')):.2f}")
    w("")
    w("Local shape test (each 48x48 window re-registered by its own best shift first):")
    for k, v in J["local"].items():
        if isinstance(v, dict) and "label" in v:
            w(f"  {k:34s} {v['label']:42s} dev>2 {100*v['dev_gt2_frac']:5.1f}%  A-only {100*v['A_only_frac']:5.1f}%  B-only {100*v['B_only_frac']:5.1f}%  windows changed {100*v['cells_any_change']:5.1f}%")
    w("")
    w("Stroke extensions (ink of the 2nd copy missing from the 1st, touching a shared stroke):")
    for k, v in J["extensions"].items():
        w(f"  {k:34s} extensions {v['extensions']:3d} ({v['ext_area']:5d} px)  isolated {v['isolated']:3d}")
    w("")
    G = J["glyphs"]
    def stats(rng):
        sup = [G[i - 1]["VOI_13"]["support"] for i in rng]; bo = [G[i - 1]["VOI_13"]["B_only"] for i in rng]
        return f"support mean {np.mean(sup):.2f} (min {min(sup):.2f})  Voigt-only ink mean {np.mean(bo):.3f} (max {max(bo):.2f})"
    w("Cipher glyphs, Lafferty close-up vs Voigt:")
    w("  name 1-12   " + stats(range(1, 13)))
    w("  tail 13-51  " + stats(range(13, 52)))
    w("  tail line 3 " + stats(range(41, 52)))
    w("")
    h = J["halo"]
    w("Halo test, Lafferty close-up speck density by distance from strokes: " + ", ".join(f"{b['r']}: {100*b['speck']:.2f}%" for b in h["LAF_C_closeup_px"]))
    w("           Voigt scan: " + ", ".join(f"{b['r']}: {100*b['speck']:.2f}%" for b in h["VOI_13_native"]))
    z = [v["robust_z"] for v in J["halftone"]]
    w(f"Halftone/texture uniformity over 51 glyphs: robust z range {min(z):.2f} .. {max(z):.2f}")
    C = J["clones"]
    for k in ("LAF_C", "VOI_13"):
        s1 = [c[k] for c in C if c["same_code"] and c[k] is not None]; s2 = [c[k] for c in C if not c["same_code"] and c[k] is not None]
        w(f"Clone test {k}: same-symbol pairs max NCC {max(s1):.2f} (median {np.median(s1):.2f}); different-symbol max {max(s2):.2f}")
    open(os.path.join(ROOT, "results", "retouch_summary.txt"), "w").write("\n".join(L) + "\n")

# --------------------------------------------------------------------------------------------- run
def frame_analysis():
    res = {}
    for f, pairs in PAIRS.items():
        res[f] = {}
        inks = {}
        for a, b, label in pairs:
            for k in (a, b):
                if k not in inks: inks[k] = ink_m(f, k)
        shape = next(iter(inks.values())).shape
        for rname, r in REG[f].items():
            region = rect(shape, *r)
            for a, b, label in pairs:
                m, aux = pair_metrics(inks[a], inks[b], region, AMIN[f])
                ca, fa = unmatched_components(inks[a], inks[b], aux["mA"], aux["dmB"], region, AMIN[f] * 2)
                cb, fb = unmatched_components(inks[b], inks[a], aux["mB"], aux["dmA"], region, AMIN[f] * 2)
                # how dark is B-only ink compared with B's typical stroke ink (faint tail or full-strength stroke?)
                typB = float(np.median(inks[b][aux["sB"]])) if aux["sB"].any() else None
                m.update(label=label, A_only_frac=fa, B_only_frac=fb, A_only_components=ca[:40], B_only_components=cb[:40],
                         B_typical_stroke_ink=typB, n_A_only=len(ca), n_B_only=len(cb))
                res[f][f"{rname}|{a}|{b}"] = m
        # heatmap figures for the main pair and the same-print floor
        base = load(f, pairs[0][0])
        for a, b, label in pairs[:2]:
            heat_png(base, inks[a], inks[b], os.path.join(FIG, f"heat-{f}-{a}-{b}.jpg"), scale=0.75 if f == "letter" else 1.0)
    return res

def glyph_analysis():
    f = "cipher"
    ids = ["LAF_C", "LAF_K", "LAF_P", "VOI_13", "GRI"]
    inks = {k: ink_m(f, k) for k in ids}
    H, W = inks["LAF_C"].shape
    rows = []
    for gi in range(1, 52):
        x0, y0, x1, y1 = [int(v * CS) for v in BOXES[gi - 1]]
        x0, y0, x1, y1 = max(0, x0 - 4), max(0, y0 - 4), min(W, x1 + 4), min(H, y1 + 4)
        A = inks["LAF_C"][y0:y1, x0:x1]
        row = dict(glyph=gi, code=MINE[gi - 1], fbi=FBI[gi - 1], desc=DESC[gi], box=[x0, y0, x1, y1])
        for k in ("VOI_13", "LAF_K", "LAF_P", "GRI"):
            # per-glyph shift refinement (+-5 px) on the blurred ink maps
            R = 5
            Bfull = inks[k]
            yy0, xx0 = max(0, y0 - R), max(0, x0 - R)
            Bw = Bfull[yy0:min(H, y1 + R), xx0:min(W, x1 + R)]
            r = cv2.matchTemplate(Bw.astype(np.float32), A.astype(np.float32), cv2.TM_CCOEFF_NORMED)
            _, mv, _, ml = cv2.minMaxLoc(r)
            dx, dy = ml[0] - (x0 - xx0), ml[1] - (y0 - yy0)
            B = Bfull[y0 + dy:y1 + dy, x0 + dx:x1 + dx]
            if B.shape != A.shape: B = Bfull[y0:y1, x0:x1]; dx = dy = 0
            region = np.ones(A.shape, bool)
            m, aux = pair_metrics(A, B, region, AMIN[f] // 2)
            sA = aux["sA"]
            # Voigt (or other copy) support of Lafferty's centreline: fraction of skeleton points with ink nearby
            Bmax = cv2.dilate(B, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5)))
            ys, xs = np.nonzero(sA)
            sup = float((Bmax[ys, xs] > 0.30).mean()) if len(ys) else None
            # chance level: the same skeleton laid on random background spots of the same copy
            ch = []
            for _ in range(60):
                ox = RNG.integers(0, W - (x1 - x0)); oy = RNG.integers(0, H - (y1 - y0))
                if abs(ox - x0) < (x1 - x0) * 1.2 and abs(oy - y0) < (y1 - y0) * 1.2: continue
                Bm = cv2.dilate(Bfull[oy:oy + (y1 - y0), ox:ox + (x1 - x0)], cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5)))
                ch.append(float((Bm[ys, xs] > 0.30).mean()) if len(ys) else 0)
            row[k] = dict(shift=[int(dx), int(dy)], ncc=float(mv), diff=float(1 - mv), support=sup, chance=float(np.median(ch)),
                          A_only=float((aux["mA"] & (aux["dmB"] > 3)).sum() / max(1, aux["mA"].sum())),
                          B_only=float((aux["mB"] & (aux["dmA"] > 3)).sum() / max(1, aux["mB"].sum())),
                          dev_median=m["centreline_dev_median"], dev_p90=m["centreline_dev_p90"],
                          width_A=m["width_A"], width_B=m["width_B"], B_ink_p95=float(np.percentile(B, 95)))
        rows.append(row)
    return rows, inks

def segment_support(inks, glyphs, path):
    """Split Lafferty's centreline into stroke segments and colour each by whether the Voigt copy has ink there."""
    f = "cipher"; A = inks["LAF_C"]; V = inks["VOI_13"]
    H, W = A.shape
    Vmax = cv2.dilate(V, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5)))
    tiles = []; segs_out = {}
    for gi in glyphs:
        x0, y0, x1, y1 = [int(v * CS) for v in BOXES[gi - 1]]
        x0, y0, x1, y1 = max(0, x0 - 4), max(0, y0 - 4), min(W, x1 + 4), min(H, y1 + 4)
        a = A[y0:y1, x0:x1]
        # Voigt crop with the per-glyph shift used in glyph_analysis
        R = 5; yy0, xx0 = max(0, y0 - R), max(0, x0 - R)
        r = cv2.matchTemplate(V[yy0:min(H, y1 + R), xx0:min(W, x1 + R)].astype(np.float32), a.astype(np.float32), cv2.TM_CCOEFF_NORMED)
        _, _, _, ml = cv2.minMaxLoc(r); dx, dy = ml[0] - (x0 - xx0), ml[1] - (y0 - yy0)
        vm = Vmax[y0 + dy:y1 + dy, x0 + dx:x1 + dx]; vv = V[y0 + dy:y1 + dy, x0 + dx:x1 + dx]
        if vm.shape != a.shape: vm = Vmax[y0:y1, x0:x1]; vv = V[y0:y1, x0:x1]
        m = clean_mask(a > THR, 12); s = thin(m)
        # remove junctions -> segments
        k = np.ones((3, 3), np.float32); nb = cv2.filter2D(s.astype(np.float32), -1, k) - 1
        seg = s & ~(nb >= 3)
        n, lab = cv2.connectedComponents(seg.astype(np.uint8), connectivity=8)
        col = np.full(a.shape + (3,), 255, np.uint8)
        # show the Voigt copy faintly underneath
        vis = (255 - np.clip(vv, 0, 1) * 160).astype(np.uint8)
        col[...] = np.dstack([vis, vis, vis])
        lst = []
        for i in range(1, n):
            sel = lab == i
            L = int(sel.sum())
            if L < 6: continue
            sup = float((vm[sel] > 0.30).mean())
            state = "supported" if sup >= 0.6 else ("partly" if sup >= 0.3 else "unsupported")
            c = {"supported": (40, 150, 40), "partly": (0, 150, 230), "unsupported": (40, 40, 220)}[state]
            col[cv2.dilate(sel.astype(np.uint8), np.ones((2, 2), np.uint8)).astype(bool)] = c
            lst.append(dict(len=L, support=sup, state=state))
        segs_out[gi] = lst
        t = cv2.resize(col, None, fx=2.2, fy=2.2, interpolation=cv2.INTER_NEAREST)
        t = cv2.copyMakeBorder(t, 22, 4, 4, 4, cv2.BORDER_CONSTANT, value=(255, 255, 255))
        cv2.putText(t, f"{gi}" + ("" if FBI[gi - 1] == "?" else f" {FBI[gi-1]}"), (4, 17), cv2.FONT_HERSHEY_SIMPLEX, 0.55, (0, 0, 0), 1)
        tiles.append(t)
    hmax = max(t.shape[0] for t in tiles)
    tiles = [cv2.copyMakeBorder(t, 0, hmax - t.shape[0], 0, 0, cv2.BORDER_CONSTANT, value=(255, 255, 255)) for t in tiles]
    per = 10
    rows = [np.hstack(tiles[i:i + per]) for i in range(0, len(tiles), per)]
    wmax = max(r.shape[1] for r in rows)
    rows = [cv2.copyMakeBorder(r, 0, 0, 0, wmax - r.shape[1], cv2.BORDER_CONSTANT, value=(255, 255, 255)) for r in rows]
    save_jpg(path, np.vstack(rows), 86)
    return segs_out

def clone_test(inks):
    """Near-identical repeats of a symbol inside one copy would betray cloning. Compare same-code pairs."""
    out = []
    H, W = inks["LAF_C"].shape
    def crop(k, gi, pad=0):
        x0, y0, x1, y1 = [int(v * CS) for v in BOXES[gi - 1]]
        return inks[k][max(0, y0 - pad):min(H, y1 + pad), max(0, x0 - pad):min(W, x1 + pad)]
    for i, j in itertools.combinations(range(1, 52), 2):
        same = MINE[i - 1] == MINE[j - 1]
        rec = dict(i=i, j=j, same_code=same)
        for k in ("LAF_C", "VOI_13"):
            a = crop(k, i); b = crop(k, j, pad=8)
            if a.shape[0] > b.shape[0] or a.shape[1] > b.shape[1]:
                a, b = crop(k, j), crop(k, i, pad=8)
            if a.shape[0] > b.shape[0] or a.shape[1] > b.shape[1] or a.std() < 1e-3: rec[k] = None; continue
            r = cv2.matchTemplate(b.astype(np.float32), a.astype(np.float32), cv2.TM_CCOEFF_NORMED)
            rec[k] = float(r.max())
        out.append(rec)
    return out

def halo_test():
    """Background brightness / speckle density as a function of distance from the strokes."""
    res = {}
    # Lafferty close-up at full resolution (halftone print photographed)
    g = cv2.imread(os.path.join(ROOT, "img", "albany-cipher-closeup.jpg"), 0).astype(np.float32)
    i = ink(cv2.GaussianBlur(g, (0, 0), 2.0), sigma_bg=61)
    m = clean_mask(i > 0.45, 200)
    d = dist_to(m)
    raw = ink(g, sigma_bg=61)
    bins = [(2, 6), (6, 12), (12, 25), (25, 50), (50, 120)]
    res["LAF_C_closeup_px"] = [dict(r=b, mean_ink=float(raw[(d >= b[0]) & (d < b[1])].mean()),
                                    speck=float((raw[(d >= b[0]) & (d < b[1])] > 0.35).mean())) for b in bins]
    # Lafferty 300-dpi bilevel scan: black-pixel density in the letter area (excluding strokes)
    k = cv2.imread(os.path.join(ROOT, "img", "sources", "lafferty-p427-scan-2017.png"), 0)
    sub = k[1350:2600, 400:1350] < 128     # letter text + cipher region of the scan
    blobs = clean_mask(sub, 30); d2 = dist_to(cv2.dilate(blobs.astype(np.uint8), None).astype(bool))
    bins2 = [(1, 3), (3, 6), (6, 12), (12, 25), (25, 60)]
    res["LAF_K_300dpi"] = [dict(r=b, speck=float(sub[(d2 >= b[0]) & (d2 < b[1])].mean())) for b in bins2]
    # Voigt scan at native resolution
    v = cv2.imread(os.path.join(ROOT, "img", "dl_albany13.jpg"), 0)
    vb = v < 128; vs = clean_mask(vb, 12); d3 = dist_to(vs)
    sel = np.zeros_like(vb); sel[20:880, 30:720] = True
    bins3 = [(1, 2), (2, 4), (4, 8), (8, 16), (16, 40)]
    res["VOI_13_native"] = [dict(r=b, speck=float(vb[(d3 >= b[0]) & (d3 < b[1]) & sel].mean())) for b in bins3]
    return res

def halftone_test():
    """Is the halftone screen the same over every glyph of the close-up (no patch inserted after printing)?"""
    g = cv2.imread(os.path.join(ROOT, "img", "albany-cipher-closeup.jpg"), 0).astype(np.float32)
    def hf_ratio(p):
        p = p - p.mean(); F = np.abs(np.fft.fftshift(np.fft.fft2(p * np.hanning(p.shape[0])[:, None] * np.hanning(p.shape[1])[None, :]))) ** 2
        h, w = F.shape; yy, xx = np.mgrid[-h // 2:h - h // 2, -w // 2:w - w // 2]
        r = np.hypot(yy / h, xx / w)
        band = (r > 0.12) & (r < 0.30)      # screen frequency band (cycles / px)
        low = (r > 0.01) & (r <= 0.12)
        return float(F[band].sum() / (F[low].sum() + 1e-9))
    vals = []
    for gi, (x0, y0, x1, y1) in enumerate(BOXES, 1):
        vals.append(dict(glyph=gi, hf=hf_ratio(g[y0:y1, x0:x1])))
    a = np.array([v["hf"] for v in vals]); z = (a - np.median(a)) / (1.4826 * np.median(np.abs(a - np.median(a))))
    for v, zz in zip(vals, z): v["robust_z"] = float(zz)
    return vals

WORD_ITEMS = [("letter", "1  l of 'Below' (marie 2017)", (160, 332, 230, 445)),
              ("letter", "2  V of 'VICTIM' (marie 2017)", (915, 455, 990, 548)),
              ("letter", "3  T of 'START' (marie 2017)", (125, 250, 220, 340)),
              ("letter", "4  B of 'But' (marie 2017)", (80, 540, 180, 632)),
              ("letter", "5  y of 'you' (marie 2017)", (245, 555, 325, 662)),
              ("letter", "6  B of 'Below'", (75, 355, 180, 448)),
              ("letter", "7  M of 'VICTIM'", (1072, 462, 1155, 548)),
              ("letter", "8  crosshair under the text", (345, 832, 465, 928)),
              ("letter", "9  'change.' (bottom line)", (60, 795, 290, 880)),
              ("envelope", "10 envelope crosshair", (70, 30, 205, 135)),
              ("envelope", "11 envelope 'TIMES-UNION' (control)", (420, 228, 790, 305))]
WORD_COLS = {"letter": ["LAF_P", "LAF_K", "VOI_13", "GRI"], "envelope": ["LAF_P", "LAF_K", "VOI_E12", "GRI_E"]}

def word_figure():
    """Side-by-side crops of the places where the copies differ, plus a control (envelope address)."""
    rows = []; H = 200
    for f, name, (x0, y0, x1, y1) in WORD_ITEMS:
        ims = {k: load(f, k) for k in WORD_COLS[f]}
        Z = H / (y1 - y0) if (x1 - x0) < 160 else 250.0 / (x1 - x0)
        cells = []
        for k in WORD_COLS[f]:
            c = cv2.resize(ims[k][y0:y1, x0:x1], None, fx=Z, fy=Z, interpolation=cv2.INTER_CUBIC)
            cells.append(cv2.cvtColor(c, cv2.COLOR_GRAY2BGR))
        A = ims[WORD_COLS[f][0]][y0:y1, x0:x1]; B = ims[WORD_COLS[f][2]][y0:y1, x0:x1]
        cells.append(cv2.resize(np.dstack([A, A, B]), None, fx=Z, fy=Z, interpolation=cv2.INTER_CUBIC))
        cells = [cv2.copyMakeBorder(c, 2, 2, 2, 2, cv2.BORDER_CONSTANT, value=(150, 150, 150)) for c in cells]
        r = np.hstack(cells)
        lab = np.full((30, r.shape[1], 3), 255, np.uint8)
        cv2.putText(lab, name, (4, 21), cv2.FONT_HERSHEY_SIMPLEX, 0.65, (0, 0, 0), 1, cv2.LINE_AA)
        rows.append(cv2.copyMakeBorder(np.vstack([lab, r]), 0, 10, 0, 0, cv2.BORDER_CONSTANT, value=(255, 255, 255)))
    # pack into two columns (first half left, second half right)
    half = (len(rows) + 1) // 2
    cols = [rows[:half], rows[half:]]
    colw = max(r.shape[1] for r in rows)
    stacks = [np.vstack([cv2.copyMakeBorder(r, 0, 0, 0, colw - r.shape[1], cv2.BORDER_CONSTANT, value=(255, 255, 255)) for r in c]) for c in cols]
    hmax = max(st.shape[0] for st in stacks)
    stacks = [cv2.copyMakeBorder(st, 0, hmax - st.shape[0], 0, 0, cv2.BORDER_CONSTANT, value=(255, 255, 255)) for st in stacks]
    rows = [np.hstack([stacks[0], np.full((hmax, 30, 3), 255, np.uint8), stacks[1]])]
    save_jpg(os.path.join(FIG, "differences.jpg"), rows[0], 84)

TWIN = {1: 23, 2: 36, 3: 17, 6: 27, 8: 33, 9: 27, 10: 28, 11: 14, 12: 18}
def name_glyph_figure():
    """Glyphs 1-12 in every copy, with the same symbol from the FBI-confirmed tail for comparison."""
    ids = ["LAF_C", "LAF_K", "VOI_13", "GRI"]
    ims = {k: load("cipher", k) for k in ids}
    Hh, Ww = ims["LAF_C"].shape
    def crop(k, gi):
        x0, y0, x1, y1 = [int(v * CS) for v in BOXES[gi - 1]]
        x0, y0, x1, y1 = max(0, x0 - 8), max(0, y0 - 8), min(Ww, x1 + 8), min(Hh, y1 + 8)
        return ims[k][y0:y1, x0:x1]
    def cell(im, h=120):
        s = h / im.shape[0]; c = cv2.resize(im, None, fx=s, fy=s, interpolation=cv2.INTER_CUBIC)
        if c.ndim == 2: c = cv2.cvtColor(c, cv2.COLOR_GRAY2BGR)
        c = cv2.copyMakeBorder(c, 0, 0, 0, max(0, 110 - c.shape[1]), cv2.BORDER_CONSTANT, value=(255, 255, 255))
        return cv2.copyMakeBorder(c, 2, 2, 2, 2, cv2.BORDER_CONSTANT, value=(150, 150, 150))
    heads = ["Lafferty close-up", "Lafferty scan", "Voigt", "Grinell", "overlay L/V", "tail twin: Lafferty", "tail twin: Voigt"]
    rows = []
    for gi in range(1, 13):
        cs = [cell(crop(k, gi)) for k in ids]
        a = crop("LAF_C", gi); v = crop("VOI_13", gi); cs.append(cell(np.dstack([a, a, v])))
        t = TWIN.get(gi)
        if t: cs += [cell(crop("LAF_C", t)), cell(crop("VOI_13", t))]
        else:
            blank = np.full((124, 114, 3), 255, np.uint8); cv2.putText(blank, "unique", (20, 66), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (120, 120, 120), 1, cv2.LINE_AA)
            cs += [blank, blank.copy()]
        hm = max(c.shape[0] for c in cs)
        cs = [cv2.copyMakeBorder(c, 0, hm - c.shape[0], 0, 0, cv2.BORDER_CONSTANT, value=(255, 255, 255)) for c in cs]
        lab = np.full((hm, 70, 3), 255, np.uint8)
        cv2.putText(lab, f"{gi}", (6, 40), cv2.FONT_HERSHEY_SIMPLEX, 0.9, (0, 0, 0), 2, cv2.LINE_AA)
        if t: cv2.putText(lab, f"tail {t}", (4, 80), cv2.FONT_HERSHEY_SIMPLEX, 0.45, (60, 60, 60), 1, cv2.LINE_AA)
        rows.append(np.hstack([lab] + cs))
    wmax = max(r.shape[1] for r in rows)
    rows = [cv2.copyMakeBorder(r, 0, 4, 0, wmax - r.shape[1], cv2.BORDER_CONSTANT, value=(255, 255, 255)) for r in rows]
    save_jpg(os.path.join(FIG, "name-glyphs.jpg"), np.vstack(rows), 86)
    return heads

def viewer_images():
    sel = {"letter": ["LAF_P", "LAF_K", "VOI_13", "GRI"],
           "cipher": ["LAF_C", "LAF_P", "LAF_K", "VOI_13", "GRI"],
           "envelope": ["LAF_P", "LAF_K", "VOI_E12", "GRI_E"]}
    scale = {"letter": 1.0, "cipher": 1.0, "envelope": 1.0}
    sizes = {}
    for f, ids in sel.items():
        for k in ids:
            im = load(f, k)
            if scale[f] != 1.0: im = cv2.resize(im, None, fx=scale[f], fy=scale[f], interpolation=cv2.INTER_AREA)
            p = os.path.join(VIEW, f"{f}_{k}.jpg")
            cv2.imwrite(p, im, [cv2.IMWRITE_JPEG_QUALITY, 74, cv2.IMWRITE_JPEG_OPTIMIZE, 1])
            sizes[f"{f}_{k}"] = os.path.getsize(p)
    return sel, sizes

def glyph_thumbs(rows):
    """Small Voigt and overlay crops per glyph for the score table."""
    d = os.path.join(FIG, "glyphs"); os.makedirs(d, exist_ok=True)
    A = load("cipher", "LAF_C"); V = load("cipher", "VOI_13")
    for r in rows:
        x0, y0, x1, y1 = r["box"]; dx, dy = r["VOI_13"]["shift"]
        a = A[y0:y1, x0:x1]; v = V[y0 + dy:y1 + dy, x0 + dx:x1 + dx]
        if v.shape != a.shape: v = V[y0:y1, x0:x1]
        h = 64; s = h / a.shape[0]
        vv = cv2.resize(v, None, fx=s, fy=s, interpolation=cv2.INTER_AREA)
        ov = cv2.resize(np.dstack([a, a, v]), None, fx=s, fy=s, interpolation=cv2.INTER_AREA)
        cv2.imwrite(os.path.join(d, f"v{r['glyph']:02d}.png"), vv)
        cv2.imwrite(os.path.join(d, f"o{r['glyph']:02d}.png"), ov)

def main():
    OUTJ["voigt_native_frame_px"] = VOI_NATIVE
    OUTJ["registration"] = {k: {a: b for a, b in v.items() if a != "M"} for k, v in meta["reg"].items() if k != "P_to_C"}
    OUTJ["frames"] = frame_analysis()
    OUTJ["local"] = local_shape_all()
    OUTJ["extensions"] = stroke_extensions()
    rows, inks = glyph_analysis()
    OUTJ["glyphs"] = rows
    name = list(range(1, 13)); refs = [17, 37, 28, 33, 41, 36, 21, 22, 29, 31, 32, 34, 35, 46, 49]
    OUTJ["segments"] = segment_support(inks, name + refs, os.path.join(FIG, "segments.jpg"))
    OUTJ["clones"] = clone_test(inks)
    OUTJ["halo"] = halo_test()
    OUTJ["halftone"] = halftone_test()
    word_figure()
    name_glyph_figure()
    sel, sizes = viewer_images()
    OUTJ["viewer"] = dict(sel=sel, sizes=sizes)
    glyph_thumbs(rows)
    json.dump(OUTJ, open(os.path.join(ROOT, "results", "retouch_metrics.json"), "w"), indent=1)
    write_summary()
    print("ok")

if __name__ == "__main__":
    main()
