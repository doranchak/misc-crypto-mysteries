"""Index of coincidence for several ways of turning the run structure into symbols."""
import os, collections, itertools, random
root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
s = open(os.path.join(root,'results','ciphertext.txt')).read().strip()
def cls3(c):
    o=ord(c)
    if 0x30<=o<=0x39: return 'D'
    if 0x21<=o<=0x2F: return 'A'
    return 'B'
runs = [''.join(g) for k,g in itertools.groupby(s, key=lambda c: c.isdigit())]
N=runs[0::2]; D=runs[1::2]
assert all(not r[0].isdigit() for r in N) and all(r.isdigit() for r in D)
def ic(seq):
    c=collections.Counter(seq); n=len(seq)
    return sum(v*(v-1) for v in c.values())/(n*(n-1)), len(c)
tok = {
 'digit-run set': [''.join(sorted(r)) for r in D],
 'digit-run string': D,
 'digit-run length': [len(r) for r in D],
 'nondigit len+class': [(len(r),cls3(r[0])) for r in N],
 'token (dlen, next nlen, class)': [(len(D[i]),len(N[i+1]),cls3(N[i+1][0])) for i in range(len(D))],
 'digit run missing-set': [''.join(sorted(set('0123456789')-set(r))) for r in D],
 'first digit': [r[0] for r in D],
 'last digit': [r[-1] for r in D],
 'digit sum mod 26': [sum(map(int,r))%26 for r in D],
}
for k,v in tok.items():
    x,nd=ic(v)
    print(f'{k:34s} n={len(v):3d} distinct={nd:3d} IC={x:.4f}')
