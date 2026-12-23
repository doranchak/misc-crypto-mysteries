import sys, math; sys.path.insert(0, 'work')
from k25lib import *
EF = dict(zip(AZ, [8.2,1.5,2.8,4.3,12.7,2.2,2.0,6.1,7.0,0.15,0.77,4.0,2.4,6.7,7.5,1.9,0.095,6.0,6.3,9.1,2.8,0.98,2.4,0.15,2.0,0.074]))
U = keyed('UNMASKED'); u = U.index
D, P = K4D, K4P
xD = [AZ.index(c) for c in D]
S = [None] + [U[(xD[i] + xD[i-1]) % 26] for i in range(1, 162)]
t = [(u(P[k]) + u(P[k-1]) - u(S[k])) % 26 for k in range(1, 162)]
res = []
for an, A in [('std', AZ), ('UNMASKED', U), ('KRYPTOS', keyed('KRYPTOS'))]:
    for kk in range(26):
        for sg in (1, -1):
            pt = ''.join(A[(sg*v + kk) % 26] for v in t)
            res.append((sum(math.log(EF[c]/100) for c in pt)/len(pt), an, kk, sg, pt))
res.sort(key=lambda r: -r[0])
for r in res[:4]: print('%.3f %s k=%d sg=%d' % r[:4])
best = res[0][4]
Sd = ''.join(S[1:])
# interleave options
print('S', Sd[:40]); print('T', best[:40])
for name, seq in [('S0T0', ''.join(a+b for a, b in zip(Sd, best))), ('T0S0', ''.join(b+a for a, b in zip(Sd, best))),
                  ('S1T0', ''.join(a+b for a, b in zip(Sd[1:], best))), ('T1S0', ''.join(b+a for a, b in zip(Sd, best[1:])))]:
    open('results/interleave_' + name + '.txt', 'w').write(seq + '\n')
    from ngram import score
    print(name, round(score(seq)/(len(seq)-3), 3))
