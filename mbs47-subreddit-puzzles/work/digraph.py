"""digraph.py: Playfair / Two-square / Four-square decryption helpers (5x5, J->I)."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import letters, qscore
A25 = 'ABCDEFGHIKLMNOPQRSTUVWXYZ'

def square(key, merge='J'):
    k = letters(key).replace('J', 'I')
    seen = []
    for c in k + A25:
        if c not in seen: seen.append(c)
    return ''.join(seen)

def pf_dec_pair(sq, a, b):
    ia, ib = sq.index(a), sq.index(b)
    ra, ca, rb, cb = ia // 5, ia % 5, ib // 5, ib % 5
    if ra == rb:
        return sq[ra * 5 + (ca - 1) % 5], sq[rb * 5 + (cb - 1) % 5]
    if ca == cb:
        return sq[((ra - 1) % 5) * 5 + ca], sq[((rb - 1) % 5) * 5 + cb]
    return sq[ra * 5 + cb], sq[rb * 5 + ca]

def pairs_of(ct):
    t = letters(ct).replace('J', 'I')
    return [t[i:i + 2] for i in range(0, len(t) - 1, 2)]

def playfair_dec(ct, key):
    sq = square(key) if len(key) != 25 else key
    out = []
    for p in pairs_of(ct):
        a, b = pf_dec_pair(sq, p[0], p[1])
        out.append(a + b)
    return ''.join(out)

def foursquare_dec(ct, k1, k2, plain=A25):
    s2 = square(k1) if len(k1) != 25 else k1  # top-right
    s3 = square(k2) if len(k2) != 25 else k2  # bottom-left
    out = []
    for p in pairs_of(ct):
        i, j = s2.index(p[0]), s3.index(p[1])
        r1, c2 = i // 5, i % 5
        r2, c1 = j // 5, j % 5
        out.append(plain[r1 * 5 + c1] + plain[r2 * 5 + c2])
    return ''.join(out)

def twosquare_dec(ct, k1, k2, vertical=True):
    s1 = square(k1) if len(k1) != 25 else k1
    s2 = square(k2) if len(k2) != 25 else k2
    out = []
    for p in pairs_of(ct):
        i, j = s1.index(p[0]), s2.index(p[1])
        r1, c1, r2, c2 = i // 5, i % 5, j // 5, j % 5
        if vertical:
            if c1 == c2: out.append(p)  # transparency
            else: out.append(s1[r1 * 5 + c2] + s2[r2 * 5 + c1])
        else:
            if r1 == r2: out.append(p[1] + p[0])
            else: out.append(s1[r1 * 5 + c2] + s2[r2 * 5 + c1])
    return ''.join(out)
