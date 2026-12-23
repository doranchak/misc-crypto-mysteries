"""Try mapping the dark sum s_i = D_i + D_(i-1) (std, mod 26) to plaintext through known alphabets."""
import sys, math; sys.path.insert(0, 'work')
from k25lib import *
from collections import Counter
EF = dict(zip(AZ, [8.2,1.5,2.8,4.3,12.7,2.2,2.0,6.1,7.0,0.15,0.77,4.0,2.4,6.7,7.5,1.9,0.095,6.0,6.3,9.1,2.8,0.98,2.4,0.15,2.0,0.074]))
x = [AZ.index(c) for c in K4D]
s = [(x[i] + x[i-1]) % 26 for i in range(1, len(x))]
res = []
for an, A in [('std', AZ), ('UNMASKED', keyed('UNMASKED')), ('KRYPTOS', keyed('KRYPTOS')), ('rev', AZ[::-1]),
              ('UNMASKED-rev', keyed('UNMASKED')[::-1]), ('QUADRIPARTITE', keyed('QUADRIPARTITE')),
              ('VOCABULARY', keyed('VOCABULARY')), ('WELTANSCHAUUNG', keyed('WELTANSCHAUUNG'))]:
    for k in range(26):
        for sign in (1, -1):
            pt = ''.join(A[(sign * v + k) % 26] for v in s)
            ll = sum(math.log(EF[c] / 100) for c in pt) / len(pt)
            res.append((ll, an, k, sign, pt))
res.sort(key=lambda r: -r[0])
for r in res[:8]: print('%.3f %s k=%d sign=%d' % r[:4])
# reference: English text letters average log prob
ref = "TIMESGLORYISTOCALMCONTENDINGKINGSTOUNMASKFALSEHOODANDBRINGTRUTHTOLIGHTTOSTAMPTHESEALOFTIMEINAGEDTHINGS"
print('English ref %.3f' % (sum(math.log(EF[c]/100) for c in ref)/len(ref)))
open('results/dark_sum_alpha.txt', 'w').write('\n'.join('%.3f %s k=%d sign=%d %s' % r for r in res[:40]))
