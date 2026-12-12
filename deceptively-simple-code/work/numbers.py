import json, sys, numpy as np
from sympy import factorint, integer_nthroot
g = np.array(json.load(open(sys.argv[1])))
def b36(n):
    s='0123456789abcdefghijklmnopqrstuvwxyz'; o=''
    while n: o=s[n%36]+o; n//=36
    return o or '0'
variants = {}
for nm, m in [('g',g),('fliplr',g[:,::-1]),('flipud',g[::-1]),('rot180',g[::-1,::-1])]:
    variants[nm+'_rowmajor'] = ''.join(map(str,m.flatten()))
    variants[nm+'_colmajor'] = ''.join(map(str,m.T.flatten()))
for nm, bits in variants.items():
    for inv in [0,1]:
        b = bits if not inv else ''.join('1' if c=='0' else '0' for c in bits)
        n = int(b,2)
        f = factorint(n, limit=10**6)
        pw = [k for k in range(2,8) if integer_nthroot(n,k)[1]]
        print(nm, 'inv' if inv else '', n, 'b36', b36(n), 'factors(partial)', f, 'powers', pw, 'mod17', n%17)
