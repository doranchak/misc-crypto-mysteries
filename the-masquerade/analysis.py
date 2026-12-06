#!/usr/bin/env python3
"""
The Masquerade — glyph extraction and structural analysis.

Reads cipher.png, extracts the 49 glyph tiles, models each as a 5x5 lattice
bitmap (3x3 nodes + 12 edge cells), classifies glyphs under several
equivalences (exact, dihedral D4, graph-isomorphism, "line part only"),
and writes data.json for build_report.py.

Usage:  python3 analysis.py
"""
import json
import itertools
import os
import random
from collections import Counter, defaultdict
from math import comb

HERE = os.path.dirname(os.path.abspath(__file__))
PNG = os.path.join(HERE, "cipher.png")

# ---------------------------------------------------------------- extraction
TILE_X0, TILE_Y0, TILE_PX = 88, 312, 48     # first tile origin and size (px)
PITCH_X, PITCH_Y = 64, 80                   # tile pitch (px)
COLS, ROWS = 10, 5                          # layout in the image (slot 0 is blank)


def extract_glyphs():
    from PIL import Image
    px = Image.open(PNG).convert("L").load()
    glyphs = []
    for r in range(ROWS):
        for c in range(COLS):
            if r == 0 and c == 0:
                continue                    # blank slot: no tile drawn
            x0, y0 = TILE_X0 + PITCH_X * c, TILE_Y0 + PITCH_Y * r
            # lattice cells are 8px; node centres at offsets 8, 24, 40 inside the tile
            m = [[1 if px[x0 + 8 + 8 * i, y0 + 8 + 8 * j] > 200 else 0
                  for i in range(5)] for j in range(5)]
            glyphs.append(m)
    assert len(glyphs) == 49
    return glyphs


# ------------------------------------------------------------------ D4 group
def apply(name, m):
    n = len(m)
    f = {
        "id":   lambda r, c: (r, c),
        "r90":  lambda r, c: (c, n - 1 - r),
        "r180": lambda r, c: (n - 1 - r, n - 1 - c),
        "r270": lambda r, c: (n - 1 - c, r),
        "fh":   lambda r, c: (r, n - 1 - c),      # mirror left<->right
        "fv":   lambda r, c: (n - 1 - r, c),      # mirror top<->bottom
        "tr":   lambda r, c: (c, r),              # transpose
        "ta":   lambda r, c: (n - 1 - c, n - 1 - r),
    }[name]
    out = [[0] * n for _ in range(n)]
    for r in range(n):
        for c in range(n):
            r2, c2 = f(r, c)
            out[r2][c2] = m[r][c]
    return out


D4 = ["id", "r90", "r180", "r270", "fh", "fv", "tr", "ta"]


def key(m):
    return "".join("".join(map(str, r)) for r in m)


def unkey(s):
    return [[int(s[5 * j + i]) for i in range(5)] for j in range(5)]


def relset(a, b):
    """D4 elements e with e(a) == b."""
    return [e for e in D4 if apply(e, a) == b]


# -------------------------------------------------------------- graph model
NODES = [(j, i) for j in (0, 2, 4) for i in (0, 2, 4)]


def components(m):
    pos = [p for p in NODES if m[p[0]][p[1]]]
    par = {p: p for p in pos}

    def f(x):
        while par[x] != x:
            par[x] = par[par[x]]
            x = par[x]
        return x
    for (j, i) in pos:
        if i < 4 and m[j][i + 1]:
            par[f((j, i))] = f((j, i + 2))
        if j < 4 and m[j + 1][i]:
            par[f((j, i))] = f((j + 2, i))
    cs = defaultdict(list)
    for p in pos:
        cs[f(p)].append(p)
    return list(cs.values())


def line_part(m):
    """Keep only components with >=2 nodes (drop isolated dots)."""
    out = [[0] * 5 for _ in range(5)]
    for c in components(m):
        if len(c) >= 2:
            for (j, i) in c:
                out[j][i] = 1
            for (j, i) in c:
                if i < 4 and m[j][i + 1] and (j, i + 2) in c:
                    out[j][i + 1] = 1
                if j < 4 and m[j + 1][i] and (j + 2, i) in c:
                    out[j + 1][i] = 1
    return out


def iso_key(m):
    """Canonical form of the abstract graph (nodes+edges), ignoring lattice position."""
    nodes = [p for p in NODES if m[p[0]][p[1]]]
    idx = {p: k for k, p in enumerate(nodes)}
    edges = []
    for (j, i) in nodes:
        if i < 4 and m[j][i + 1]:
            edges.append((idx[(j, i)], idx[(j, i + 2)]))
        if j < 4 and m[j + 1][i]:
            edges.append((idx[(j, i)], idx[(j + 2, i)]))
    n = len(nodes)
    adj = [set() for _ in range(n)]
    for a, b in edges:
        adj[a].add(b)
        adj[b].add(a)
    col = [len(adj[v]) for v in range(n)]
    for _ in range(n):
        new = [(col[v], tuple(sorted(col[u] for u in adj[v]))) for v in range(n)]
        mp = {c: i for i, c in enumerate(sorted(set(new)))}
        col = [mp[c] for c in new]
    classes = defaultdict(list)
    for v in range(n):
        classes[col[v]].append(v)
    ks = sorted(classes)
    best = None
    for combo in itertools.product(*[list(itertools.permutations(classes[k])) for k in ks]):
        order = [v for grp in combo for v in grp]
        pos = {v: i for i, v in enumerate(order)}
        e = tuple(sorted(tuple(sorted((pos[a], pos[b]))) for a, b in edges))
        k2 = (tuple(col[v] for v in order), e)
        if best is None or k2 < best:
            best = k2
    return (n, best)


def d4_canon(m):
    return min(key(apply(e, m)) for e in D4)


def classify(glyphs, keyfn):
    ids, seen = [], {}
    for m in glyphs:
        k = keyfn(m)
        if k not in seen:
            seen[k] = len(seen)
        ids.append(seen[k])
    return ids


# ------------------------------------------------------------------- stats
def ic(seq):
    n = len(seq)
    c = Counter(seq)
    return sum(v * (v - 1) for v in c.values()) / (n * (n - 1))


def palindrome_windows(seq, L):
    return [i for i in range(len(seq) - L + 1)
            if all(seq[i + k] == seq[i + L - 1 - k] for k in range(L // 2))]


def shuffle_p(seq, L, trials=20000, seed=5):
    rnd = random.Random(seed)
    real = len(palindrome_windows(seq, L))
    ge = 0
    for _ in range(trials):
        s = seq[:]
        rnd.shuffle(s)
        if len(palindrome_windows(s, L)) >= real:
            ge += 1
    return real, ge / trials


def main():
    glyphs = extract_glyphs()
    keys = [key(m) for m in glyphs]

    # structural sanity: every lit edge has both end nodes lit
    for m in glyphs:
        for j in range(5):
            for i in range(5):
                if m[j][i] and (j % 2) != (i % 2):
                    ends = [(j - 1, i), (j + 1, i)] if j % 2 else [(j, i - 1), (j, i + 1)]
                    assert all(m[a][b] for a, b in ends)
    adj = conn = 0
    for m in glyphs:
        for (j, i) in NODES:
            if m[j][i]:
                if i < 4 and m[j][i + 2]:
                    adj += 1
                    conn += m[j][i + 1]
                if j < 4 and m[j + 2][i]:
                    adj += 1
                    conn += m[j + 1][i]

    d4 = classify(glyphs, d4_canon)
    iso = classify(glyphs, iso_key)
    line = classify(glyphs, lambda m: d4_canon(line_part(m)))
    n_exact = len(set(keys))

    # subgroup class counts
    def sub_count(elems):
        return len({min(key(apply(e, m)) for e in elems) for m in glyphs})
    subgroups = {
        "none": 1 and n_exact,
        "rotations (C4)": sub_count(["id", "r90", "r180", "r270"]),
        "rot180 only": sub_count(["id", "r180"]),
        "mirror L/R only": sub_count(["id", "fh"]),
        "mirror T/B only": sub_count(["id", "fv"]),
        "full D4": sub_count(D4),
    }

    # orientation of each glyph relative to the first glyph of its D4 class
    first = {}
    for i, c in enumerate(d4):
        first.setdefault(c, i)
    orient = [relset(glyphs[first[d4[i]]], glyphs[i]) for i in range(49)]

    # all same-class pairs and their relative D4 element(s)
    pairs = []
    for i in range(49):
        for j in range(i + 1, 49):
            if d4[i] == d4[j]:
                pairs.append({"i": i, "j": j, "rel": relset(glyphs[i], glyphs[j])})
    unamb = Counter(p["rel"][0] for p in pairs if len(p["rel"]) == 1)

    dup = defaultdict(list)
    for i, k in enumerate(keys):
        dup[k].append(i)
    duplicates = [v for v in dup.values() if len(v) > 1]

    cnt = Counter(d4)
    n = 49
    p_ = 1 / 26
    tail9 = sum(comb(n, k) * p_ ** k * (1 - p_) ** (n - k) for k in range(9, n + 1))
    chi2 = sum((v - n / 26) ** 2 / (n / 26) for v in cnt.values()) + (26 - len(cnt)) * (n / 26)

    # periodic-orientation test: does any period p make same-class pairs at multiples of p identical?
    periodic_ok = []
    for p in range(2, 49):
        ok, used = True, 0
        for pr in pairs:
            if (pr["j"] - pr["i"]) % p == 0:
                used += 1
                if keys[pr["i"]] != keys[pr["j"]]:
                    ok = False
        if ok and used:
            periodic_ok.append((p, used))

    stats = {
        "n_glyphs": 49,
        "n_unique_exact": n_exact,
        "duplicates": duplicates,
        "subgroup_class_counts": subgroups,
        "n_d4": len(cnt),
        "d4_counts_sorted": sorted(cnt.values(), reverse=True),
        "n_iso": len(set(iso)),
        "n_line": len(set(line)),
        "ic": ic(d4),
        "ic_random26": 1 / 26,
        "chi2_uniform26": chi2,
        "p_tail_ge9": tail9,
        "adjacent_lit_pairs": adj,
        "adjacent_connected": conn,
        "pair_relation_counts": dict(unamb),
        "periodic_orientation_consistent_periods": periodic_ok,
        "pal7": palindrome_windows(d4, 7),
        "pal5": palindrome_windows(d4, 5),
        "pal7_shuffle_p": shuffle_p(d4, 7)[1],
        "pal5_shuffle_p": shuffle_p(d4, 5)[1],
        "expected_distinct_if_uniform26": 26 * (1 - (25 / 26) ** 49),
    }

    out = {
        "glyphs": keys,
        "d4": d4, "iso": iso, "line": line,
        "orient": orient,
        "pairs": pairs,
        "stats": stats,
    }
    with open(os.path.join(HERE, "data.json"), "w") as f:
        json.dump(out, f)
    print(json.dumps(stats, indent=1))


if __name__ == "__main__":
    main()
