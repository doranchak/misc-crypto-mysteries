import sys, math
sys.path.insert(0, '.')
from ct import CT, W1, W2
import string
# French letter freq (%)
FR = dict(zip(string.ascii_lowercase, [7.6,0.9,3.3,3.7,14.7,1.1,0.9,0.7,7.5,0.6,0.05,5.5,3.0,7.1,5.8,2.5,1.4,6.7,7.9,7.2,6.3,1.6,0.05,0.4,0.3,0.1]))
EN = dict(zip(string.ascii_lowercase, [8.2,1.5,2.8,4.3,12.7,2.2,2.0,6.1,7.0,0.15,0.8,4.0,2.4,6.7,7.5,1.9,0.1,6.0,6.3,9.1,2.8,1.0,2.4,0.15,2.0,0.07]))
alphs = {'26': string.ascii_lowercase, '25-w': string.ascii_lowercase.replace('w',''),
         '25-j': string.ascii_lowercase.replace('j',''), '25-k': string.ascii_lowercase.replace('k',''),
         '24-jw': string.ascii_lowercase.replace('j','').replace('w',''), '24-kw': 'abcdefghijlmnopqrstuvxyz'}
res = []
for an, A in alphs.items():
    n = len(A)
    for d in (1, -1):
        for s in range(n):
            pt = ''.join(A[(d*c + s) % n] for c in CT)
            for ln, F in (('fr', FR), ('en', EN)):
                sc = sum(math.log(F[ch]/100) for ch in pt)
                res.append((sc, an, d, s, ln, pt))
res.sort(reverse=True)
for r in res[:6]:
    print(round(r[0],1), r[1:5])
