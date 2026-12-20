#!/usr/bin/env python3
"""Decode every part of the "Secret Codes" card (r/codes 1ynkkk4).

The transcription below was made by zooming into src/friend-secret-codes-card.png
(2448x3264).  Every letter carries its centre in original-image pixels, listed in
READING ORDER, so the visualizer can draw the reading path on the photo.

Writes results/solution.json (used by build_report.py) and prints a summary.
Run:  python3 -I work/solve.py   (from the report folder)
"""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)

# ---------------------------------------------------------------- part 1 ---
# 1a: clockwise spiral, inward, from "Start ->" at the top-left T.
P1A = [  # (glyph as written, reading, x, y)
    ("T", "T", 665, 1360), ("H", "H", 790, 1360), ("I", "I", 905, 1355),
    ("S", "S", 995, 1345), ("C", "C", 1090, 1340),                      # top row ->
    ("A", "A", 1085, 1445), ("R", "R", 1105, 1550), ("D", "D", 1120, 1660),  # right col v
    ("I", "I", 1130, 1785), ("S", "S", 1065, 1795), ("F", "F", 990, 1815),
    ("R", "R", 935, 1825), ("O", "O", 855, 1840), ("M", "M", 775, 1845),  # bottom row <-
    # The last ten cells (left column up, row 2 right, then down and left into the
    # core) spell the sender's name.  Per the repo's privacy rule the name is not
    # transcribed here; it is legible in the photo.  The 7th of the ten is a
    # lighter, crossbar-less "Λ" (see report: open questions).
    ("#", "#", 720, 1730), ("#", "#", 695, 1610), ("#", "#", 685, 1490),  # left col ^
    ("#", "#", 775, 1470), ("#", "#", 865, 1475), ("Λ", "#", 920, 1465),
    ("#", "#", 975, 1465),                                               # row 2 ->
    ("#", "#", 990, 1565), ("#", "#", 1010, 1660),                       # down v
    ("#", "#", 930, 1670),                                               # left <-
]
# 1b: clockwise, starting at H (no start mark; the only start that reads).
P1B = [
    ("H", "H", 1275, 1180), ("A", "A", 1385, 1165), ("V", "V", 1390, 1250),
    ("I", "I", 1390, 1335), ("N", "N", 1300, 1340), ("G", "G", 1220, 1345),
    ("F", "F", 1220, 1265), ("U", "U", 1215, 1170), ("N", "N", 1215, 1115),
    ("?", "?", 1200, 990),
]
# 1c: anticlockwise spiral, inward, from the top-right I.
P1C = [
    ("I", "I", 1760, 1265), ("M", "M", 1650, 1270), ("P", "P", 1530, 1285),
    ("O", "O", 1530, 1415), ("S", "S", 1535, 1530), ("S", "S", 1610, 1530),
    ("I", "I", 1695, 1530), ("B", "B", 1780, 1530), ("L", "L", 1770, 1415),
    ("E", "E", 1660, 1405),
]

# ---------------------------------------------------------------- part 2 ---
# 2a: dash-separated numbers, "|" = word break, "." = full stop.
P2A = [  # (number, x, y)  ; None = word break
    (8, 690, 2080), (1, 780, 2070), (16, 890, 2060), (16, 1030, 2050), (25, 1165, 2040),
    None,
    (19, 1390, 2020), (20, 1540, 2010), (18, 1675, 2000), (21, 1835, 2000),
    (7, 1925, 2000), (7, 2010, 1990), (12, 690, 2315), (9, 820, 2300),
    (14, 940, 2285), (7, 1070, 2280),
]
# 2b: four lines, each written backwards.  Positions left-to-right as on card.
P2B = [
    [("O", 480, 2480), ("T", 540, 2485), (" ", 620, 2480),   # faint erased mark = gap
     ("Y", 670, 2460), ("R", 750, 2455), ("T", 820, 2450)],
    [("D", 305, 2640), ("N", 360, 2635), ("A", 425, 2630), ("T", 490, 2620),
     ("S", 555, 2615), ("R", 630, 2615), ("E", 690, 2610), ("D", 755, 2600),
     ("N", 830, 2600), ("U", 895, 2585)],
    [("E", 295, 2770), ("G", 335, 2760), ("N", 390, 2745), ("A", 455, 2740),
     ("R", 510, 2730), ("T", 555, 2720), ("S", 610, 2715), (" ", 700, 2700),
     ("S", 780, 2685), ("I", 820, 2680), ("H", 870, 2680), ("T", 950, 2670)],
    [("E", 340, 2875), ("G", 400, 2870), ("A", 480, 2850), ("U", 540, 2840),
     ("G", 610, 2840), ("N", 695, 2820), ("A", 780, 2810), ("L", 870, 2800)],
]

# ---------------------------------------------------------------- part 3 ---
# (number, phrase, bbox of phrase x0,y0,x1,y1, centre of the number)
P3 = [
    (5, "do not",   (1600, 2175, 1835, 2255), (1545, 2230)),
    (3, "crunch",   (1600, 2265, 1855, 2345), (1545, 2325)),
    (5, "the card", (1600, 2350, 1865, 2430), (1545, 2410)),
    (1, "you are",  (1625, 2445, 1865, 2525), (1550, 2505)),
    (7, "holding",  (1630, 2545, 1860, 2625), (1550, 2595)),
    (4, "please",   (1630, 2610, 1810, 2695), (1550, 2665)),
]
# six blanks, two rows of three (centres)
P3_BLANKS = [(1635, 2770), (1765, 2752), (1885, 2730),
             (1635, 2890), (1765, 2870), (1870, 2843)]
P3_ORDER = ["please", "do not", "crunch", "the card", "you are", "holding"]


def signed_area(pts):
    """Shoelace sum in image coordinates (y down): > 0 means clockwise on screen."""
    s = 0.0
    for (x1, y1), (x2, y2) in zip(pts, pts[1:] + pts[:1]):
        s += x1 * y2 - x2 * y1
    return s / 2.0


def turning(pts):
    """Sum of signed turning angles (degrees) along the path; + = clockwise on screen."""
    import math
    tot = 0.0
    for a, b, c in zip(pts, pts[1:], pts[2:]):
        h1 = math.atan2(b[1] - a[1], b[0] - a[0])
        h2 = math.atan2(c[1] - b[1], c[0] - b[0])
        d = math.degrees(h2 - h1)
        while d > 180: d -= 360
        while d < -180: d += 360
        tot += d
    return tot


def a1z26(n):
    return chr(64 + n)


def main():
    out = {}
    lines = []

    for key, path, label in (("1a", P1A, "symbol drawn next to it: clockwise; starts at Start ->"),
                             ("1b", P1B, "symbol: clockwise; starts at H"),
                             ("1c", P1C, "symbol: anticlockwise; starts at top-right I")):
        txt = "".join(r for _, r, _, _ in path)
        pts = [(x, y) for _, _, x, y in path]
        t = turning(pts)
        out[key] = {"glyphs": [g for g, _, _, _ in path],
                    "reading": [r for _, r, _, _ in path],
                    "pts": pts, "turning_deg": round(t, 1)}
        lines.append(f"{key}: {len(path):2d} letters, path turning {t:+7.1f} deg "
                     f"({'clockwise' if t > 0 else 'anticlockwise'}; {label}) -> {txt}")

    # 2a
    words, cur = [], ""
    for item in P2A:
        if item is None:
            words.append(cur); cur = ""
        else:
            cur += a1z26(item[0])
    words.append(cur)
    out["2a"] = {"items": [None if i is None else {"n": i[0], "x": i[1], "y": i[2], "letter": a1z26(i[0])}
                           for i in P2A],
                 "plain": " ".join(words) + "."}
    lines.append(f"2a: A1Z26 -> {out['2a']['plain']}")
    assert out["2a"]["plain"] == "HAPPY STRUGGLING."

    # 2b
    rev = []
    for ln in P2B:
        s = "".join(c for c, _, _ in ln)
        rev.append(" ".join(s[::-1].split()))
    out["2b"] = {"lines": [[{"c": c, "x": x, "y": y} for c, x, y in ln] for ln in P2B],
                 "as_written": [" ".join("".join(c for c, _, _ in ln).split()) for ln in P2B],
                 "reversed": rev, "plain": " ".join(rev)}
    lines.append(f"2b: each line reversed -> {out['2b']['plain']}")
    assert out["2b"]["plain"] == "TRY TO UNDERSTAND THIS STRANGE LANGUAGE"

    # 3
    by = {p: (n, bb, nc) for n, p, bb, nc in P3}
    out["3"] = {"items": [{"n": n, "phrase": p, "bbox": bb, "num": nc} for n, p, bb, nc in P3],
                "blanks": P3_BLANKS, "order": P3_ORDER,
                "plain": " ".join(P3_ORDER).upper(),
                "numbers_in_order": [by[p][0] for p in P3_ORDER]}
    lines.append(f"3 : phrases in sentence order -> {out['3']['plain']}")
    lines.append(f"    numbers read in that order: {out['3']['numbers_in_order']}")

    os.makedirs(os.path.join(ROOT, "results"), exist_ok=True)
    with open(os.path.join(ROOT, "results", "solution.json"), "w") as f:
        json.dump(out, f, ensure_ascii=False, indent=1)
    with open(os.path.join(ROOT, "results", "solve_output.txt"), "w") as f:
        f.write("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
