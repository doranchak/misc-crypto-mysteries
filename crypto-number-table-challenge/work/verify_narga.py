"""Check Narga's posted plaintext: find every (segmentation, row key, column key) that turns it into
the 192 cipher numbers.  Pure constraint search, no language model.

A plaintext O or 0 may be enciphered with either look-alike cell (row 6 col 3 or row 7 col 4);
the search reports which cell each O used.  Narga's lower-case i is the lone I cell.
"""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from data import TABLE, LABELS, CIPHER, NARGA

P = NARGA.replace(" ", "").upper()
LOOK = {"O": "O0", "0": "O0"}            # look-alike characters

cells = [(TABLE[r][c], r, c) for r in range(10) for c in range(10)]


def matches(cellstr, pos):
    if pos + len(cellstr) > len(P):
        return False
    for k, ch in enumerate(cellstr):
        p = P[pos + k]
        if ch != p and not (ch in LOOK and p in LOOK[ch]):
            return False
    return True


sols = []
sys.setrecursionlimit(5000)


def dfs(pos, k, rmap, cmap, rused, cused, seg):
    """rmap: cipher row digit -> base row index; cmap likewise for columns."""
    if k == len(CIPHER):
        if pos == len(P):
            sols.append((dict(rmap), dict(cmap), list(seg)))
        return
    if pos >= len(P):
        return
    rd, cd = CIPHER[k][0], CIPHER[k][1]
    for s, r, c in cells:
        if not matches(s, pos):
            continue
        # row consistency
        newr = newc = False
        if rd in rmap:
            if rmap[rd] != r:
                continue
        else:
            if r in rused:
                continue
            newr = True
        if cd in cmap:
            if cmap[cd] != c:
                continue
        else:
            if c in cused:
                continue
            newc = True
        if newr:
            rmap[rd] = r; rused.add(r)
        if newc:
            cmap[cd] = c; cused.add(c)
        seg.append((s, r, c))
        dfs(pos + len(s), k + 1, rmap, cmap, rused, cused, seg)
        seg.pop()
        if newr:
            del rmap[rd]; rused.discard(r)
        if newc:
            del cmap[cd]; cused.discard(c)
        if len(sols) > 50:
            return


dfs(0, 0, {}, {}, set(), set(), [])
print("plaintext chars:", len(P), " solutions:", len(sols))
out = []
for rmap, cmap, seg in sols:
    rowkey = "".join(next((d for d, r in rmap.items() if r == i), "?") for i in range(10))
    colkey = "".join(next((d for d, c in cmap.items() if c == i), "?") for i in range(10))
    o_cells = [(CIPHER[k], LABELS[r] + LABELS[c]) for k, (s, r, c) in enumerate(seg) if s in "O0"]
    print("row key (cipher digit for base rows 1..9,0):", rowkey)
    print("col key (cipher digit for base cols 1..9,0):", colkey)
    print("O/0 cells used:", o_cells)
    out.append({"rowkey": rowkey, "colkey": colkey, "cells": [s for s, r, c in seg]})
json.dump(out, open(os.path.join(os.path.dirname(__file__), "..", "results", "narga_key_recovery.json"), "w"), indent=1)
