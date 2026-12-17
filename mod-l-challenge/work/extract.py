"""Extract the MOD-L digit streams from the six posted PNGs.

Every image is a 1200x1200 two-colour render centred on (599.5, 599.5).
Angles are measured clockwise from East (the image's +x axis, i.e. the
standard math angle with y pointing down), which is where the decoded main
image starts.  Each image yields one base-4 digit per slot; the "level"
reported is the natural reading (bigger feature = bigger digit), see the
per-shape notes below.

Run:  /opt/homebrew/bin/python3.11 -I work/extract.py   (from the folder root)
Writes results/transcription.json and prints a summary.
"""
import json
import math
import os
import sys

import cv2
import numpy as np
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "src")
CX = CY = 599.5
N28 = 360 / 28


def load(name):
    return np.array(Image.open(os.path.join(SRC, name)).convert("L")) < 128


def east_angle(x, y):
    """Clockwise angle from East in image coordinates, degrees in [0, 360)."""
    return math.degrees(math.atan2(y - CY, x - CX)) % 360


def ray(mask, ang_e, r0=0.0, r1=700.0, step=0.25):
    """Sample the mask along a ray at East-based angle ang_e."""
    a = math.radians(ang_e)
    rs = np.arange(r0, r1, step)
    xs = np.round(CX + np.cos(a) * rs).astype(int)
    ys = np.round(CY + np.sin(a) * rs).astype(int)
    ok = (xs >= 0) & (ys >= 0) & (xs < mask.shape[1]) & (ys < mask.shape[0])
    v = np.zeros(len(rs), bool)
    v[ok] = mask[ys[ok], xs[ok]]
    return rs, v


# ---------------------------------------------------------------- star shapes
def star(name):
    """Polygon whose vertex radii carry the digits; 4 longer marker spikes."""
    m = load(name).astype(np.uint8)
    cs, _ = cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    c = max(cs, key=cv2.contourArea)
    ap = cv2.approxPolyDP(c, 2.0, True)[:, 0, :]
    verts = sorted((east_angle(x, y), math.hypot(x - CX, y - CY)) for x, y in ap)
    radii = np.array([r for _, r in verts])
    marker_r = radii.max() - 30
    data = [r for _, r in verts if r < marker_r]
    # four evenly spaced radius levels
    lo, hi = min(data), max(data)
    stepr = (hi - lo) / 3
    out = []
    for a, r in verts:
        if r >= marker_r:
            out.append({"angle": round(a, 2), "radius": round(r, 1), "marker": True})
        else:
            out.append({"angle": round(a, 2), "radius": round(r, 1),
                        "level": int(round((r - lo) / stepr))})
    levels = [o["level"] for o in out if "level" in o]
    return {"vertices": out, "levels": levels, "n_vertices": len(out),
            "radius_levels": [round(lo + k * stepr, 1) for k in range(4)],
            "marker_radius": round(float(radii.max()), 1)}


# ------------------------------------------------------------- ring (gallery 3)
def ring(name):
    """Dark ring; white bars poke outward from the white disc. Bar length = digit."""
    m = load(name)
    slots = []
    for e in range(28):
        a = N28 * e + N28 / 2          # slot centres sit half a slot past East
        rs, v = ray(m, a)
        r = rs[np.argmax(v)]           # first dark pixel = end of the white bar
        lvl = int(round((r - 250) / 30))
        slots.append({"slot": e, "angle": round(a, 2), "white_radius": float(r), "level": lvl})
    return {"slots": slots, "levels": [s["level"] for s in slots],
            "rule": "white radius 250/280/310/340 px = 0/1/2/3 (250 = no bar)"}


# --------------------------------------------------------- triangle (gallery 1)
def rtri(a_e):
    """Radius of the base equilateral triangle (apothem 244.5, apex up)."""
    best = 1e9
    for nrm in (330, 90, 210):        # edge normals, East-based
        c = math.cos(math.radians(a_e - nrm))
        if c > 0.01:
            best = min(best, 244.5 / c)
    return best


def triangle(name):
    """Edge of slot e is pushed inward by level*17.4 px from the base triangle."""
    m = load(name)
    slots = []
    for e in range(28):
        c = N28 * e + N28 / 2
        ds = []
        for a in np.arange(c - 3, c + 3.01, 0.25):
            rs, v = ray(m, a)
            r = rs[np.nonzero(v)[0][-1]]
            ds.append(r - rtri(a))
        d = float(np.median(ds))
        slots.append({"slot": e, "angle": round(c, 2), "inset_px": round(-d, 1),
                      "level": int(round(-d / 17.4))})
    return {"slots": slots, "levels": [s["level"] for s in slots],
            "rule": "inset 0/17.4/34.8/52.2 px = 0/1/2/3"}


# ----------------------------------------------------------- spiral (gallery 5)
def spiral(name):
    """Spiral from East (inner end) clockwise through 280 deg in 10-deg segments;
    segment thickness = digit."""
    m = load(name)
    slots = []
    for e in range(28):
        a = 10 * e + 5
        rs, v = ray(m, a)
        idx = np.nonzero(v)[0]
        runs = np.split(idx, np.nonzero(np.diff(idx) > 1)[0] + 1)
        run = max(runs, key=len)
        t = float(rs[run[-1]] - rs[run[0]])
        slots.append({"slot": e, "angle": a, "thickness_px": t,
                      "level": int(round((t - 20.5) / 18.2))})
    return {"slots": slots, "levels": [s["level"] for s in slots],
            "rule": "thickness 21/39/57/75 px = 0/1/2/3"}


# ------------------------------------------------------------- blob (gallery 4)
def blob(name):
    """Egg-shaped blob with 28 radial bars, one per slot centred on 12.857*e deg.
    The bars' side edges sit at 0.8/2.2/3.6/5.0 deg from the slot centre, set
    per *gap*: both edges facing one gap move together.  Digit = how far the
    two edges intrude into the gap (gap 11.0/8.4/5.7/2.9 deg = 0/1/2/3)."""
    m = load(name)
    # first-white radius profile (bars are attached to the blob)
    step = 0.05
    angs = np.arange(0, 360, step)
    prof = []
    for a in angs:
        rs, v = ray(m, a, step=0.5)
        prof.append(rs[np.argmin(v)] if not v.all() else rs[-1])
    prof = np.array(prof)
    w = int(6 / step)
    base = np.array([prof[np.arange(i - w, i + w + 1) % len(prof)].min() for i in range(len(prof))])
    lift = prof - base
    edges = []   # (centre, left, right) per bar, measured at mid-height
    above = lift > 40
    start = int(np.argmin(above))
    order = np.roll(np.arange(len(prof)), -start)
    runs, cur = [], []
    for i in order:
        if above[i]:
            cur.append(i)
        elif cur:
            runs.append(cur); cur = []
    if cur:
        runs.append(cur)
    for run in runs:
        tip = np.median(prof[run]); bse = tip - np.median(lift[run]); mid = (tip + bse) / 2
        a0 = angs[run[0]] - 3
        samp = np.arange(a0, a0 + len(run) * step + 6, 0.01)
        vals = []
        for a in samp:
            t = math.radians(a)
            vals.append(m[int(round(CY + math.sin(t) * mid)), int(round(CX + math.cos(t) * mid))])
        vals = np.array(vals); c = len(vals) // 2
        lo = c
        while lo > 0 and vals[lo - 1]:
            lo -= 1
        hi = c
        while hi < len(vals) - 1 and vals[hi + 1]:
            hi += 1
        edges.append(((samp[lo] + samp[hi]) / 2 % 360, samp[lo] % 360, samp[hi] % 360))
    bars = {}
    for cen, lft, rgt in edges:
        k = int(round(cen / N28)) % 28
        bars[k] = (lft, rgt)
    assert len(bars) == 28, len(bars)
    slots = []
    for e in range(28):
        gap = (bars[(e + 1) % 28][0] - bars[e][1]) % 360
        lvl = int(round((11.0 - gap) / 2.7))
        slots.append({"slot": e, "angle": round(N28 * e + N28 / 2, 2), "gap_deg": round(gap, 2), "level": lvl})
    return {"slots": slots, "levels": [s["level"] for s in slots],
            "rule": "gap between bars e and e+1: 11.0/8.4/5.7/2.9 deg = 0/1/2/3"}


def main():
    out = {
        "challenge": star("challenge_zo0c8aagh18i1.png"),
        "gallery1_triangle": triangle("gallery1_triangle_13wwx5b0128i1.png"),
        "gallery2_star": star("gallery2_star_t0c2bvc0128i1.png"),
        "gallery3_ring": ring("gallery3_ring_iu9piyd0128i1.png"),
        "gallery4_blob": blob("gallery4_blob_yxjyqze0128i1.png"),
        "gallery5_spiral": spiral("gallery5_spiral_61byhzf0128i1.png"),
    }
    with open(os.path.join(ROOT, "results", "transcription.json"), "w") as f:
        json.dump(out, f, indent=1)
    from collections import Counter
    for k, v in out.items():
        lv = v["levels"]
        print(f"{k:20s} n={len(lv):2d} counts={dict(sorted(Counter(lv).items()))}")
        print("   ", "".join(map(str, lv)))


if __name__ == "__main__":
    sys.exit(main())
