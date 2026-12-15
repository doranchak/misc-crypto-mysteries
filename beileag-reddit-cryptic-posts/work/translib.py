"""Transposition families used in the searches (all positions 0-based; text incl. spaces/punctuation)."""
import itertools

def rail_rows(N, k, off=0):
    cyc = 2 * k - 2
    return [((i + off) % cyc) if ((i + off) % cyc) < k else cyc - ((i + off) % cyc) for i in range(N)]

def rail_perm(N, k, off=0, row_order=None):
    """ct position i holds plaintext index perm[i] (rows read in row_order; redefence if given)."""
    rows = rail_rows(N, k, off)
    rank = {r: j for j, r in enumerate(row_order)} if row_order else {r: r for r in range(k)}
    return sorted(range(N), key=lambda i: (rank[rows[i]], i))

def col_perm(N, order):
    """Columnar: write rows of width W=len(order), read columns in 'order' (irregular last row)."""
    W = len(order)
    return [p for c in order for p in range(c, N, W)]

def amsco_perm(N, order, start):
    W = len(order); grid = {}; pos = 0; r = 0; size = start
    while pos < N:
        for c in range(W):
            if pos >= N: break
            L = min(size, N - pos); grid[(r, c)] = list(range(pos, pos + L)); pos += L; size = 3 - size
        r += 1
    return [p for c in order for rr in range(r) for p in grid.get((rr, c), [])]

def mysz_perm(N, key):
    W = len(key); out = []
    for rank in sorted(set(key)):
        cols = [c for c in range(W) if key[c] == rank]
        for r in range(-(-N // W)):
            for c in cols:
                p = r * W + c
                if p < N: out.append(p)
    return out

def weak_orders(W):
    for k in range(1, W + 1):
        for t in itertools.product(range(k), repeat=W):
            if len(set(t)) == k: yield t

def base_routes(R, C):
    rt = {}
    rt['rows'] = [(r, c) for r in range(R) for c in range(C)]
    rt['rows_boustro'] = [(r, c if r % 2 == 0 else C - 1 - c) for r in range(R) for c in range(C)]
    rt['cols'] = [(r, c) for c in range(C) for r in range(R)]
    rt['cols_boustro'] = [(r if c % 2 == 0 else R - 1 - r, c) for c in range(C) for r in range(R)]
    d = [[(r, s - r) for r in range(R) if 0 <= s - r < C] for s in range(R + C - 1)]
    rt['diag'] = [x for cells in d for x in cells]
    rt['diag_rev'] = [x for cells in d for x in cells[::-1]]
    rt['diag_boustro'] = [x for i, cells in enumerate(d) for x in (cells if i % 2 == 0 else cells[::-1])]
    sp = []; top, bot, left, right = 0, R - 1, 0, C - 1
    while top <= bot and left <= right:
        for c in range(left, right + 1): sp.append((top, c))
        for r in range(top + 1, bot + 1): sp.append((r, right))
        if top < bot:
            for c in range(right - 1, left - 1, -1): sp.append((bot, c))
        if left < right:
            for r in range(bot - 1, top, -1): sp.append((r, left))
        top += 1; bot -= 1; left += 1; right -= 1
    rt['spiral'] = sp; rt['spiral_out'] = sp[::-1]
    return rt

def all_routes(R, C):
    out = {}
    for name, rt in base_routes(R, C).items():
        for sym in range(8):
            rr = [((R - 1 - r) if sym & 2 else r, (C - 1 - c) if sym & 1 else c) for r, c in rt]
            if sym & 4: rr = rr[::-1]
            out['%s_s%d' % (name, sym)] = rr
    return out

def route_perm(a, b):
    """Plaintext written along route a, read along route b -> ct position i holds pt index perm[i]."""
    idx = {cell: j for j, cell in enumerate(a)}
    return [idx[cell] for cell in b]

def apply_dec(ct, perm):
    pt = [''] * len(ct)
    for i, p in enumerate(perm): pt[p] = ct[i]
    return ''.join(pt)

def apply_enc(pt, perm):
    return ''.join(pt[p] for p in perm)
