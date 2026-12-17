"""Reading orders over the upper-right triangle (blank cells skipped)."""
from common import load_grid, upper_cells, NR, NC

g = load_grid()
U = set(upper_cells())


def rows(rev=False):
    o = []
    for r in range(NR):
        cs = [c for c in range(NC) if (r, c) in U]
        o += [(r, c) for c in (cs[::-1] if rev else cs)]
    return o


def cols(rev=False):
    o = []
    for c in range(NC):
        rs = [r for r in range(NR) if (r, c) in U]
        o += [(r, c) for r in (rs[::-1] if rev else rs)]
    return o


def diags(outward=True, down=True):
    ks = list(range(1, NC))  # cells with c - r = k
    if not outward:
        ks = ks[::-1]
    o = []
    for k in ks:
        cells = [(r, r + k) for r in range(NR) if r + k < NC]
        o += cells if down else cells[::-1]
    return o


def antidiags(rev_each=False):
    o = []
    for s in range(NR + NC):
        cells = [(r, s - r) for r in range(NR) if 0 <= s - r < NC and (r, s - r) in U]
        o += cells[::-1] if rev_each else cells
    return o


def snake_rows():
    o = []
    for r in range(NR):
        cs = [c for c in range(NC) if (r, c) in U]
        o += [(r, c) for c in (cs if r % 2 == 0 else cs[::-1])]
    return o


def snake_diags():
    o = []
    for i, k in enumerate(range(1, NC)):
        cells = [(r, r + k) for r in range(NR) if r + k < NC]
        o += cells if i % 2 == 0 else cells[::-1]
    return o


orders = {
    "rows L-R": rows(),
    "rows R-L": rows(True),
    "rows L-R, bottom row first": [x for r in range(NR - 1, -1, -1)
                                   for x in [(r, c) for c in range(NC) if (r, c) in U]],
    "columns T-B": cols(),
    "columns B-T": cols(True),
    "columns T-B, right column first": [x for c in range(NC - 1, -1, -1)
                                        for x in [(r, c) for r in range(NR) if (r, c) in U]],
    "diagonals from main outward, each down": diags(True, True),
    "diagonals from main outward, each up": diags(True, False),
    "diagonals from corner inward, each down": diags(False, True),
    "diagonals from corner inward, each up": diags(False, False),
    "anti-diagonals": antidiags(),
    "anti-diagonals, each reversed": antidiags(rev_each=True),
    "anti-diagonals, backward": antidiags()[::-1],
    "snake rows": snake_rows(),
    "snake diagonals": snake_diags(),
}
orders = {k: [(r, c) for r, c in v if g[r][c] is not None] for k, v in orders.items()}
for k, v in orders.items():
    assert len(v) == 118 and len(set(v)) == 118, (k, len(v))

