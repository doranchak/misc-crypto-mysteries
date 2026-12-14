"""Test running-sum (progressive/difference) readings: P_i = P_{i-1} +/- c_i (mod n), continuous or reset per word."""
import sys, math, string
sys.path.insert(0, '.')
from ct import CT, W1, W2
FR = dict(zip(string.ascii_lowercase, [7.6,0.9,3.3,3.7,14.7,1.1,0.9,0.7,7.5,0.6,0.05,5.5,3.0,7.1,5.8,2.5,1.4,6.7,7.9,7.2,6.3,1.6,0.05,0.4,0.3,0.1]))
words = W1 + W2
res = []
for an, A in (('26', string.ascii_lowercase), ('25-w', string.ascii_lowercase.replace('w', '')), ('25-j', string.ascii_lowercase.replace('j',''))):
    n = len(A)
    for sgn in (1, -1):
        for start in range(n):
            # continuous
            p = start; out = []
            for c in CT:
                p = (p + sgn*c) % n; out.append(A[p])
            s = ''.join(out); sc = sum(math.log(FR[ch]/100) for ch in s)
            res.append((sc, 'cont', an, sgn, start, s))
            # reset each word: first letter = start + c
            out = []
            for w in words:
                p = start
                for c in w:
                    p = (p + sgn*c) % n; out.append(A[p])
                out.append(' ')
            s = ''.join(out); sc = sum(math.log(FR[ch]/100) for ch in s if ch != ' ')
            res.append((sc, 'word', an, sgn, start, s))
res.sort(reverse=True)
with open('../results/progressive_scan.txt', 'w') as fo:
    for r in res: fo.write(f'{r[0]:.1f}\t{r[1]}\t{r[2]}\t{r[3]}\t{r[4]}\t{r[5]}\n')
for r in res[:5]: print(round(r[0], 1), r[1:5])
