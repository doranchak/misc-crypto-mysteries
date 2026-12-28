"""Clockwise-reading Bifid (period 2) as used in r/codes vl228z.
Square: alphabetical 5x5 without K (K -> C), row-major:
    A B C D E / F G H I J / L M N O P / Q R S T U / V W X Y Z
For each plaintext pair p1=(R1,C1), p2=(R2,C2): write
    R1 R2
    C1 C2
and read the four digits clockwise from the top-left: R1 R2 C2 C1 -> ct1=G[R1][R2], ct2=G[C2][C1].
An odd final letter is read R C -> unchanged.
"""
import sys
G = 'ABCDEFGHIJLMNOPQRSTUVWXYZ'
POS = {c: divmod(i, 5) for i, c in enumerate(G)}

def clean(t):
    return ''.join('C' if c == 'K' else c for c in t.upper() if c.isalpha())

def encrypt(pt):
    pt = clean(pt); out = []
    for i in range(0, len(pt) - 1, 2):
        (r1, c1), (r2, c2) = POS[pt[i]], POS[pt[i + 1]]
        out += [G[r1 * 5 + r2], G[c2 * 5 + c1]]
    if len(pt) % 2: out.append(pt[-1])
    return ''.join(out)

def decrypt(ct):
    ct = clean(ct); out = []
    for i in range(0, len(ct) - 1, 2):
        (a, b), (c, d) = POS[ct[i]], POS[ct[i + 1]]   # a=R1 b=R2 c=C2 d=C1
        out += [G[a * 5 + d], G[b * 5 + c]]
    if len(ct) % 2: out.append(ct[-1])
    return ''.join(out)

if __name__ == '__main__':
    ct = open(sys.argv[1]).read().strip()
    pt = decrypt(ct)
    print(pt)
    intended = clean('OUR WHITE WINTER WHEAT STARTS ITS JOURNEY IN THE THUMB OF MICHIGAN WHERE GENERATIONS OF FAMILY '
                     'FARMERS GROW AND HARVEST THE WHEAT WITH CARE AND CONSIDERATION MAKING IT PRIMED FOR THE '
                     'TRISCUIT CRACKERS YOU LOVE')
    re_ct = encrypt(intended)
    assert encrypt(pt) == ct, 'round trip failed'
    diffs = [(i, ct[i], re_ct[i]) for i in range(len(ct)) if ct[i] != re_ct[i]]
    print('length', len(ct), 'intended length', len(intended))
    print('ciphertext letters differing from a correct encryption of the intended text:', diffs)
    print('plaintext letters differing:', [(i, pt[i], intended[i]) for i in range(len(pt)) if pt[i] != intended[i]])
