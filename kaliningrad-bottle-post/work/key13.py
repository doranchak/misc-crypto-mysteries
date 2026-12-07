"""The shared 13x13 fill order of the bottle post, rebuilt from the rule published by
Craig Vander Galien (2026-12-06, doi:10.5281/zenodo.24912058), written independently here.

Rule: list the 169 cells in snake order (row 0 left->right, row 1 right->left, ...).
Each pass: freeze the list of still-empty cells (snake order), visit its first cell, then
advance by 2, 3, 4, ..., 12, 1, 2, ... until the next index falls past the end; the visited
cells get the next plaintext numbers. Repeat until all 169 cells are numbered.
Optional slip: on pass 11 the third advance is 5 instead of 4.
"""
N = 13


def snake():
    out = []
    for r in range(N):
        cols = range(N) if r % 2 == 0 else range(N - 1, -1, -1)
        out.extend((r, c) for c in cols)
    return out


def schedule(slip, pass_no):
    """Yield the advances for one pass."""
    seq = [2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 1]
    k = 0
    while True:
        a = seq[k % 12]
        if slip and pass_no == 11 and k == 2:
            a = 5
        yield a
        k += 1


def key(slip=True, slip_mode='shift'):
    """Return grid[r][c] = 1-based plaintext number placed in that cell."""
    empty = snake()
    grid = [[0] * N for _ in range(N)]
    n = 0
    p = 0
    while empty:
        p += 1
        idx = 0
        visit = []
        adv = schedule(False, p)
        if slip and p == 11:
            # third advance lengthened by one; afterwards the ordinary schedule resumes
            seq = [2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 1]
            def gen():
                k = 0
                while True:
                    a = seq[k % 12]
                    if k == 2:
                        a += 1
                    yield a
                    k += 1
            adv = gen()
        while idx < len(empty):
            visit.append(empty[idx])
            idx += next(adv)
        for (r, c) in visit:
            n += 1
            grid[r][c] = n
        vs = set(visit)
        empty = [x for x in empty if x not in vs]
    return grid


def order(slip=True):
    """cells in plaintext order: list of (r, c) for plaintext numbers 1..169."""
    g = key(slip)
    pos = {}
    for r in range(N):
        for c in range(N):
            pos[g[r][c]] = (r, c)
    return [pos[i] for i in range(1, N * N + 1)]


def encipher(plain, slip=True):
    """Place up to 169 plaintext letters by the key; return 13 rows (copy order)."""
    g = key(slip)
    rows = []
    for r in range(N):
        rows.append(''.join(plain[g[r][c] - 1] if g[r][c] - 1 < len(plain) else '.' for c in range(N)))
    return rows


def decipher(cells, slip=True):
    """cells: dict (r,c)->letter (missing cells absent). Returns plaintext with '?' for gaps."""
    return ''.join(cells.get(rc, '?') for rc in order(slip))


if __name__ == '__main__':
    for row in key(True):
        print(' '.join('%3d' % v for v in row))
