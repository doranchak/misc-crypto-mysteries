"""Brute-force the transposition options of the model so that a candidate plaintext stream re-encrypts to the ciphertext exactly."""
import sys, os, itertools
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cipher
def enc(stream, R, C, colstart_right, col_snake, col_first_up, row_snake, row_first_rev, zipmode):
    K = [[None] * C for _ in range(R)]
    order = list(range(C))[::-1] if colstart_right else list(range(C))
    i = 0
    for j, c in enumerate(order):
        up = col_first_up ^ (col_snake and j % 2 == 1)
        for r in (range(R - 1, -1, -1) if up else range(R)): K[r][c] = stream[i]; i += 1
    out = []
    for r in range(R):
        rev = row_first_rev ^ (row_snake and r % 2 == 1)
        out.append(K[r][::-1] if rev else K[r][:])
    if zipmode:
        for g in range(R // 2):
            a, b = out[g], out[R - 1 - g]
            for j in range(zipmode - 1, C, 2): a[j], b[j] = b[j], a[j]
    return [''.join(x) for x in out]
def dec(rows, colstart_right, col_snake, col_first_up, row_snake, row_first_rev, zipmode):
    """inverse of enc (returns the shifted stream)"""
    R, C = len(rows), len(rows[0])
    out = [list(x) for x in rows]
    if zipmode:
        for g in range(R // 2):
            a, b = out[g], out[R - 1 - g]
            for j in range(zipmode - 1, C, 2): a[j], b[j] = b[j], a[j]
    K = []
    for r in range(R):
        rev = row_first_rev ^ (row_snake and r % 2 == 1)
        K.append(out[r][::-1] if rev else out[r])
    order = list(range(C))[::-1] if colstart_right else list(range(C))
    s = []
    for j, c in enumerate(order):
        up = col_first_up ^ (col_snake and j % 2 == 1)
        s += [K[r][c] for r in (range(R - 1, -1, -1) if up else range(R))]
    return ''.join(s)
OPTS = list(itertools.product((0, 1), (0, 1), (0, 1), (0, 1), (0, 1), (0, 1, 2)))
