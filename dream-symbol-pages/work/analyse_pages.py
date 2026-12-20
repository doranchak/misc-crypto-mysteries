"""Ink-layer separation + connected-component glyph inventory for the two
dream-journal pages (No. 24 and No. 25) posted by u/blackrid3r (r/Dreams rtbpr4).

Run:  /opt/homebrew/bin/python3.11 -I work/analyse_pages.py   (from the report folder)

Outputs (results/):
  layers_p24.jpg / layers_p25.jpg   colour-separated ink layers (blue / red / black)
  components.json                   every text-scale blue component: page, bbox, cluster id
  clusters.json                     cluster summary (size, exemplar bbox, mean size)
  cluster_sheet.png                 sprite sheet of the 60 largest clusters
  stats.json                        headline numbers used by index.html
"""
import json, os, sys
import cv2
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
SRC = os.path.join(ROOT, "src", "img")
OUT = os.path.join(ROOT, "results")
os.makedirs(OUT, exist_ok=True)

PAGES = {
    "p24": "rtbpr4_02_nhjjlubka0981.jpg",
    "p25": "rtbpr4_03_98p3u6qka0981.jpg",
}


def page_mask(img, hsv):
    """Largest bright, low-saturation region = the photographed page."""
    S, V = hsv[..., 1], hsv[..., 2]
    paper = ((V > 150) & (S < 70)).astype(np.uint8)
    paper = cv2.morphologyEx(paper, cv2.MORPH_CLOSE, np.ones((41, 41), np.uint8))
    n, lab, st, _ = cv2.connectedComponentsWithStats(paper, 8)
    big = 1 + np.argmax(st[1:, cv2.CC_STAT_AREA])
    m = (lab == big).astype(np.uint8)
    cnts, _ = cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    hull = cv2.convexHull(max(cnts, key=cv2.contourArea))
    out = np.zeros_like(m)
    cv2.fillPoly(out, [hull], 1)
    out = cv2.erode(out, np.ones((25, 25), np.uint8))
    return out.astype(bool)


def layers(img):
    hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
    H, S, V = [hsv[..., i].astype(int) for i in range(3)]
    pm = page_mask(img, hsv)
    blue = (H > 100) & (H < 132) & (S > 90) & (V > 50) & pm
    red = ((H < 10) | (H > 160)) & (S > 90) & (V > 80) & pm
    black = (V < 95) & ~blue & ~red & pm
    return pm, blue, red, black


def descriptor(patch):
    """32x32 aspect-preserving, blurred, unit-norm bitmap."""
    h, w = patch.shape
    s = 28.0 / max(h, w)
    nh, nw = max(1, int(round(h * s))), max(1, int(round(w * s)))
    small = cv2.resize(patch.astype(np.float32), (nw, nh), interpolation=cv2.INTER_AREA)
    canvas = np.zeros((32, 32), np.float32)
    y0, x0 = (32 - nh) // 2, (32 - nw) // 2
    canvas[y0:y0 + nh, x0:x0 + nw] = small
    canvas = cv2.GaussianBlur(canvas, (5, 5), 1.2)
    v = canvas.ravel() - canvas.mean()
    n = np.linalg.norm(v)
    return v / n if n > 0 else v


def main():
    comps = []
    stats = {}
    for key, fn in PAGES.items():
        img = cv2.imread(os.path.join(SRC, fn))
        pm, blue, red, black = layers(img)
        vis = np.full_like(img, 255)
        vis[black] = (40, 40, 40)
        vis[red] = (40, 40, 220)
        vis[blue] = (200, 80, 20)
        vis[~pm] = (235, 235, 235)
        small = cv2.resize(vis, (vis.shape[1] // 3, vis.shape[0] // 3), interpolation=cv2.INTER_AREA)
        cv2.imwrite(os.path.join(OUT, f"layers_{key}.jpg"), small, [cv2.IMWRITE_JPEG_QUALITY, 82])
        for name, m in (("blue", blue), ("red", red), ("black", black)):
            stats[f"{key}_{name}_ink_px"] = int(m.sum())
        stats[f"{key}_page_px"] = int(pm.sum())

        b = cv2.morphologyEx(blue.astype(np.uint8), cv2.MORPH_CLOSE, np.ones((3, 3), np.uint8))
        n, lab, st, cen = cv2.connectedComponentsWithStats(b, 8)
        kept = big = tiny = 0
        for i in range(1, n):
            x, y, w, h, a = st[i]
            if a < 60:
                tiny += 1
                continue
            if h > 170 or w > 420:  # drawings, long rules, joined clusters
                big += 1
                continue
            patch = (lab[y:y + h, x:x + w] == i)
            comps.append({"page": key, "x": int(x), "y": int(y), "w": int(w), "h": int(h),
                          "area": int(a), "_d": descriptor(patch)})
            kept += 1
        stats[f"{key}_blue_components_text"] = kept
        stats[f"{key}_blue_components_large"] = big
        stats[f"{key}_blue_specks_dropped"] = tiny

    # Leader clustering: a component joins the first cluster whose leader it
    # matches with correlation >= THR and a similar aspect ratio / size.
    THR = 0.80
    D = np.stack([c["_d"] for c in comps])
    order = sorted(range(len(comps)), key=lambda i: -comps[i]["area"])
    leaders, members = [], []
    for i in order:
        c = comps[i]
        ar = np.log((c["w"] + 1) / (c["h"] + 1))
        best, bs = -1, THR
        if leaders:
            L = np.array(leaders)
            sims = D[L] @ D[i]
            for j in np.argsort(-sims)[:25]:
                if sims[j] < THR:
                    break
                lc = comps[leaders[j]]
                lar = np.log((lc["w"] + 1) / (lc["h"] + 1))
                if abs(lar - ar) < 0.35 and 0.55 < c["area"] / lc["area"] < 1.8:
                    best, bs = j, sims[j]
                    break
        if best < 0:
            leaders.append(i)
            members.append([i])
            c["cluster"] = len(leaders) - 1
        else:
            members[best].append(i)
            c["cluster"] = best

    # renumber clusters by size
    rank = sorted(range(len(members)), key=lambda k: -len(members[k]))
    newid = {old: new for new, old in enumerate(rank)}
    for c in comps:
        c["cluster"] = newid[c["cluster"]]
    clusters = []
    for new, old in enumerate(rank):
        mem = members[old]
        lead = comps[leaders[old]]
        clusters.append({"id": new, "size": len(mem), "leader": {k: lead[k] for k in ("page", "x", "y", "w", "h")},
                         "mean_h": float(np.mean([comps[i]["h"] for i in mem])),
                         "mean_w": float(np.mean([comps[i]["w"] for i in mem]))})

    sizes = np.array([c["size"] for c in clusters])
    N = len(comps)
    stats.update({
        "threshold": THR,
        "components": N,
        "clusters": len(clusters),
        "singletons": int((sizes == 1).sum()),
        "singleton_share_of_components": float((sizes == 1).sum() / N),
        "components_in_top10_clusters": int(sizes[:10].sum()),
        "top10_share": float(sizes[:10].sum() / N),
        "clusters_size_ge5": int((sizes >= 5).sum()),
        "size_hist": {str(k): int((sizes == k).sum()) for k in range(1, 6)} | {">5": int((sizes > 5).sum())},
        "top_sizes": sizes[:30].tolist(),
    })

    # Repetition split by glyph size: small components (dots, rings, hooks)
    # versus large compound glyphs.
    def split(lo, hi):
        sel = [c for c in comps if lo <= c["area"] < hi]
        if not sel:
            return None
        rep = sum(1 for c in sel if clusters[c["cluster"]]["size"] > 1)
        return {"n": len(sel), "in_repeated_cluster": rep, "share": rep / len(sel)}
    stats["by_area"] = {"60-300": split(60, 300), "300-1500": split(300, 1500),
                        "1500-4000": split(1500, 4000), "4000+": split(4000, 10 ** 9)}

    # sprite sheet of top 60 clusters, 6 exemplars each
    imgs = {k: cv2.imread(os.path.join(SRC, fn)) for k, fn in PAGES.items()}
    cell, per, rows = 72, 6, 60
    sheet = np.full((rows * (cell + 6), 70 + per * (cell + 4), 3), 255, np.uint8)
    for r in range(rows):
        cl = clusters[r]
        mem = [c for c in comps if c["cluster"] == r][:per]
        cv2.putText(sheet, f"#{r}", (2, r * (cell + 6) + 30), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 0, 0), 1)
        cv2.putText(sheet, f"x{cl['size']}", (2, r * (cell + 6) + 52), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 0, 180), 1)
        for j, c in enumerate(mem):
            pad = 6
            im = imgs[c["page"]]
            y0, y1 = max(0, c["y"] - pad), c["y"] + c["h"] + pad
            x0, x1 = max(0, c["x"] - pad), c["x"] + c["w"] + pad
            crop = im[y0:y1, x0:x1]
            s = cell / max(crop.shape[:2])
            crop = cv2.resize(crop, (max(1, int(crop.shape[1] * s)), max(1, int(crop.shape[0] * s))), interpolation=cv2.INTER_AREA)
            yy, xx = r * (cell + 6) + 3, 70 + j * (cell + 4)
            sheet[yy:yy + crop.shape[0], xx:xx + crop.shape[1]] = crop
    cv2.imwrite(os.path.join(OUT, "cluster_sheet.png"), sheet)
    # two-column preview of the 24 largest groups for the report body
    rh = cell + 6
    half = 12
    left, right = sheet[:half * rh], sheet[half * rh:2 * half * rh]
    gap = np.full((left.shape[0], 30, 3), 255, np.uint8)
    cv2.imwrite(os.path.join(OUT, "cluster_sheet_top24.png"), np.hstack([left, gap, right]))

    for c in comps:
        c.pop("_d")
    json.dump(comps, open(os.path.join(OUT, "components.json"), "w"))
    json.dump(clusters, open(os.path.join(OUT, "clusters.json"), "w"))
    json.dump(stats, open(os.path.join(OUT, "stats.json"), "w"), indent=1)
    print(json.dumps(stats, indent=1))


if __name__ == "__main__":
    main()
