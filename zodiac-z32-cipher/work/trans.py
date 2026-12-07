"""Reading-order (transposition) families for a 32-symbol cipher drawn as 17 + 15.
A permutation `perm` means plaintext[k] = cipher[perm[k]]. Every family is included in
both directions (perm and its inverse), since we do not know which way Zodiac went."""
from itertools import permutations

N = 32


def inv(p):
    q = [0] * len(p)
    for k, v in enumerate(p):
        q[v] = k
    return q


def grid_cells(R, C, n=N):
    """Cells of an R x C grid filled row-major with n symbols (blanks at the end)."""
    return [(i // C, i % C) for i in range(n)]


def routes(R, C, n=N):
    cells = grid_cells(R, C, n)
    cs = set(cells)
    idx = {c: i for i, c in enumerate(cells)}
    out = {}

    def add(name, order):
        order = [c for c in order if c in cs]
        if len(order) == n and len(set(order)) == n:
            out[name] = [idx[c] for c in order]

    rows = [(r, c) for r in range(R) for c in range(C)]
    cols = [(r, c) for c in range(C) for r in range(R)]
    add('rows', rows)
    add('cols', cols)
    add('rows-snake', [(r, c if r % 2 == 0 else C - 1 - c) for r in range(R) for c in range(C)])
    add('cols-snake', [(r if c % 2 == 0 else R - 1 - r, c) for c in range(C) for r in range(R)])
    add('diag', [(r, d - r) for d in range(R + C) for r in range(R) if 0 <= d - r < C])
    add('antidiag', [(r, d - (R - 1 - r)) for d in range(R + C) for r in range(R) if 0 <= d - (R - 1 - r) < C])
    # spiral
    sp, t, b, l, rr = [], 0, R - 1, 0, C - 1
    while t <= b and l <= rr:
        sp += [(t, c) for c in range(l, rr + 1)]
        sp += [(r, rr) for r in range(t + 1, b + 1)]
        if t < b:
            sp += [(b, c) for c in range(rr - 1, l - 1, -1)]
        if l < rr:
            sp += [(r, l) for r in range(b - 1, t, -1)]
        t, b, l, rr = t + 1, b - 1, l + 1, rr - 1
    add('spiral', sp)
    # the 8 symmetries of each route (flip rows / cols, reverse order)
    res = {}
    for name, p in out.items():
        order = [cells[i] for i in p]
        for fr in (0, 1):
            for fc in (0, 1):
                o2 = [((R - 1 - r) if fr else r, (C - 1 - c) if fc else c) for r, c in order]
                for rev in (0, 1):
                    o3 = o2[::-1] if rev else o2
                    if all(c in cs for c in o3):
                        res[f'{R}x{C} {name} fr{fr}fc{fc}{" rev" if rev else ""}'] = [idx[c] for c in o3]
    return res


def knight(R, C, n=N):
    """Z340-style diagonal stepping: plaintext k at ((r0 + k*dr) mod R, (c0 + k*dc) mod C),
    skipping blank cells; kept when the stepping visits every cell once."""
    cells = grid_cells(R, C, n)
    cs = set(cells)
    idx = {c: i for i, c in enumerate(cells)}
    res = {}
    for dr in range(R):
        for dc in range(C):
            if dr == 0 and dc == 0:
                continue
            for r0 in range(R):
                for c0 in range(C):
                    seq = [((r0 + k * dr) % R, (c0 + k * dc) % C) for k in range(R * C)]
                    if len(set(seq)) != R * C:
                        continue
                    order = [c for c in seq if c in cs]
                    res[f'{R}x{C} step({dr},{dc}) from ({r0},{c0})'] = [idx[c] for c in order]
    return res


def linear(n=N):
    res = {}
    for a in range(1, n):
        from math import gcd
        if gcd(a, n) != 1:
            continue
        for b in range(n):
            res[f'decimate a={a} b={b}'] = [(a * k + b) % n for k in range(n)]
    return res


def columnar(wmax=8, n=N):
    res = {}
    for w in range(2, wmax + 1):
        rows = (n + w - 1) // w
        for key in permutations(range(w)):
            # write plaintext in rows of width w, read column key[0], key[1], ... top to bottom
            ct = []
            for col in key:
                ct += [r * w + col for r in range(rows) if r * w + col < n]
            # ct[j] = plaintext index at cipher position j  -> perm = inverse
            res[f'columnar w={w} key={"".join(map(str, key))}'] = inv(ct)
    return res


def all_families(wmax=8):
    fam = {}
    fam.update(linear())
    for R, C in [(2, 16), (4, 8), (8, 4), (16, 2), (2, 17), (3, 11), (11, 3), (17, 2)]:
        fam.update(routes(R, C))
        fam.update(knight(R, C))
    fam.update(columnar(wmax))
    out, seen = {}, set()
    for name, p in fam.items():
        for nm, q in ((name, p), (name + ' [inverse]', inv(p))):
            t = tuple(q)
            if t not in seen:
                seen.add(t)
                out[nm] = q
    return out


if __name__ == '__main__':
    f = all_families()
    print(len(f))
