"""Paradigm Kryptos CTF (PK1-PK10): independent re-implementation of every layer,
decryption of all ten ciphertexts and exact re-encryption check.
Run: python3 kryptos_ctf.py   (no third-party packages)"""
import os
KA = "KRYPTOSABCDEFGHIJLMNQUVWXZ"
HERE = os.path.dirname(os.path.abspath(__file__))
def ct(i): return open(os.path.join(HERE, '..', 'data', f'pk{i}.txt')).read().strip()

# ---------- layers (encrypt / decrypt pairs) ----------
def q3_enc(p, key):   # Quagmire III, KRYPTOS alphabet for plaintext and cipher, indicator K (shift = KA index of key letter)
    return ''.join(KA[(KA.index(ch) + KA.index(key[i % len(key)])) % 26] for i, ch in enumerate(p))
def q3_dec(c, key):
    return ''.join(KA[(KA.index(ch) - KA.index(key[i % len(key)])) % 26] for i, ch in enumerate(c))

def key_order(word):  # columns are read in alphabetical order of the key letters (ties left to right)
    return sorted(range(len(word)), key=lambda i: (word[i], i))
def col_enc(p, word):
    w = len(word); return ''.join(p[c::w] for c in key_order(word))
def col_dec(c, word):
    w = len(word); n = len(c); h, r = divmod(n, w)
    out = [None] * n; pos = 0
    for col in key_order(word):
        L = h + (1 if col < r else 0)
        for j in range(L): out[j * w + col] = c[pos]; pos += 1
    return ''.join(out)

def spiral_path(rows, cols):
    """Cell order of the spiral used in PK9/PK10: start top-right, go down the right column,
    then left along the bottom, up the left column, right along the top, and inward (clockwise)."""
    top, bot, left, right = 0, rows - 1, 0, cols - 1; path = []
    while top <= bot and left <= right:
        for r in range(top, bot + 1): path.append((r, right))
        right -= 1
        if top <= bot and left <= right:
            for c in range(right, left - 1, -1): path.append((bot, c))
            bot -= 1
        if top <= bot and left <= right:
            for r in range(bot, top - 1, -1): path.append((r, left))
            left += 1
        if top <= bot and left <= right:
            for c in range(left, right + 1): path.append((top, c))
            top += 1
    return path
def spiral_enc(p, cols=12):   # write plaintext in rows, read along the spiral
    rows = len(p) // cols; assert rows * cols == len(p)
    return ''.join(p[r * cols + c] for r, c in spiral_path(rows, cols))
def spiral_dec(c, cols=12):
    rows = len(c) // cols; out = [None] * len(c)
    for ch, (r, cc) in zip(c, spiral_path(rows, cols)): out[r * cols + cc] = ch
    return ''.join(out)

def hill_matrix(word):
    return [[KA.index(word[3 * r + k]) for k in range(3)] for r in range(3)]
def mat_inv3(M, m=26):
    a = M
    det = (a[0][0]*(a[1][1]*a[2][2]-a[1][2]*a[2][1]) - a[0][1]*(a[1][0]*a[2][2]-a[1][2]*a[2][0])
           + a[0][2]*(a[1][0]*a[2][1]-a[1][1]*a[2][0])) % m
    di = pow(det, -1, m)
    cof = [[0]*3 for _ in range(3)]
    for i in range(3):
        for j in range(3):
            r = [x for x in range(3) if x != i]; c = [x for x in range(3) if x != j]
            minor = a[r[0]][c[0]]*a[r[1]][c[1]] - a[r[0]][c[1]]*a[r[1]][c[0]]
            cof[i][j] = (-1) ** (i + j) * minor
    return [[(cof[j][i] * di) % m for j in range(3)] for i in range(3)]  # adjugate^T * det^-1
def hill_apply(s, M):
    out = []
    for b in range(0, len(s), 3):
        v = [KA.index(x) for x in s[b:b + 3]]
        out += [KA[sum(M[r][k] * v[k] for k in range(3)) % 26] for r in range(3)]
    return ''.join(out)
def hill_enc(p, word): return hill_apply(p, hill_matrix(word))
def hill_dec(c, word): return hill_apply(c, mat_inv3(hill_matrix(word)))

# ---------- the nine published systems (keys) ----------
# Each system is a list of layers applied in ENCRYPTION order.
def systems(pk4_plain):
    return {
        1: [('Q', 'PROVENANCE')],
        2: [('T', 'MARGINS')],
        3: [('Q', 'ORDINATE'), ('Q', 'PENTIMENTO')],
        4: [('T', 'UNDERLAY'), ('Q', 'OCHRE'), ('Q', 'VERDIGRIS')],
        5: [('T', 'TWOYEARS'), ('Q', pk4_plain)],          # running key = PK4 plaintext (224 letters)
        6: [('T', 'HANDIWORK'), ('T', 'SMITHWORK'), ('Q', 'PORTAL')],
        7: [('Q', 'ANNEAL'), ('H', 'ALCHEMIST')],
        8: [('Q', 'METE'), ('Q', 'METER'), ('Q', 'METIER'), ('Q', 'MASTERY')],
        9: [('Q', 'CLEPSYDRA'), ('S', 12), ('T', 'BEAMWORK')],
    }
ENC = {'Q': q3_enc, 'T': col_enc, 'S': spiral_enc, 'H': hill_enc}
DEC = {'Q': q3_dec, 'T': col_dec, 'S': spiral_dec, 'H': hill_dec}
def encrypt(p, layers):
    for t, k in layers: p = ENC[t](p, k)
    return p
def decrypt(c, layers):
    for t, k in reversed(layers): c = DEC[t](c, k)
    return c

def solve_all():
    # PK4 first (its plaintext is PK5's running key)
    s0 = systems(None)
    pt = {4: decrypt(ct(4), s0[4])}
    S = systems(pt[4])
    for i in range(1, 10): pt[i] = decrypt(ct(i), S[i])
    # PK10 = PK1's system, then PK2's, ..., then PK9's (21 layers)
    chain = [layer for i in range(1, 10) for layer in S[i]]
    pt[10] = decrypt(ct(10), chain)
    return pt, S, chain

if __name__ == '__main__':
    pt, S, chain = solve_all()
    for i in range(1, 11):
        layers = S[i] if i < 10 else chain
        ok = encrypt(pt[i], layers) == ct(i)
        print(f'PK{i:<2} {len(ct(i)):3d} letters  layers={len(layers):2d}  re-encrypts exactly: {ok}')
        print('     ', pt[i])
