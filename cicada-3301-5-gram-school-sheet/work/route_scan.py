"""Route transpositions: write plaintext along path A of an r x c grid, read along path B.
All base paths (rows, columns, boustrophedon both ways, spirals in/out, diagonals) under the
4 shape-preserving symmetries. Prints scores and keys only."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import CT, score
def base_paths(r, c):
    P = {}
    P["rows"] = [(i, j) for i in range(r) for j in range(c)]
    P["cols"] = [(i, j) for j in range(c) for i in range(r)]
    P["rows_snake"] = [(i, j if i % 2 == 0 else c-1-j) for i in range(r) for j in range(c)]
    P["cols_snake"] = [(i if j % 2 == 0 else r-1-i, j) for j in range(c) for i in range(r)]
    # spiral clockwise from (0,0)
    sp = []; top, bot, lef, rig = 0, r-1, 0, c-1
    while top <= bot and lef <= rig:
        for j in range(lef, rig+1): sp.append((top, j))
        for i in range(top+1, bot+1): sp.append((i, rig))
        if top < bot:
            for j in range(rig-1, lef-1, -1): sp.append((bot, j))
        if lef < rig:
            for i in range(bot-1, top, -1): sp.append((i, lef))
        top += 1; bot -= 1; lef += 1; rig -= 1
    P["spiral_cw"] = sp
    P["spiral_cw_out"] = sp[::-1]
    sp2 = [(i, j) for (i, j) in sp]  # counter-clockwise = transpose-like: go down first
    sp2 = []; top, bot, lef, rig = 0, r-1, 0, c-1
    while top <= bot and lef <= rig:
        for i in range(top, bot+1): sp2.append((i, lef))
        for j in range(lef+1, rig+1): sp2.append((bot, j))
        if lef < rig:
            for i in range(bot-1, top-1, -1): sp2.append((i, rig))
        if top < bot:
            for j in range(rig-1, lef, -1): sp2.append((top, j))
        top += 1; bot -= 1; lef += 1; rig -= 1
    P["spiral_ccw"] = sp2
    P["spiral_ccw_out"] = sp2[::-1]
    diag = [(i, d-i) for d in range(r+c-1) for i in range(r) if 0 <= d-i < c]
    P["diag"] = diag
    P["diag_snake"] = [x for d in range(r+c-1) for x in ([(i, d-i) for i in range(r) if 0 <= d-i < c][::(1 if d % 2 else -1)])]
    return P
def all_paths(r, c):
    out = {}
    for nm, p in base_paths(r, c).items():
        for sym, f in (("id", lambda i, j: (i, j)), ("fh", lambda i, j: (i, c-1-j)),
                       ("fv", lambda i, j: (r-1-i, j)), ("rot", lambda i, j: (r-1-i, c-1-j))):
            out[f"{nm}/{sym}"] = [f(i, j) for (i, j) in p]
    return out
res = []
for text, tag in ((CT, "70"), (CT[:-2], "68")):
    n = len(text)
    for r in range(2, n):
        if n % r: continue
        c = n // r
        P = all_paths(r, c)
        for an, A in P.items():
            for bn, B in P.items():
                binv = {cell: k for k, cell in enumerate(B)}
                pt = "".join(text[binv[A[i]]] for i in range(n))
                for lang in ("en", "es"):
                    res.append((score(pt, lang), lang, tag, f"{r}x{c} write={an} read={bn}"))
res.sort(reverse=True)
for x in res[:25]: print(f"{x[0]:.3f} {x[1]} {x[2]} {x[3]}")
print("total", len(res))
