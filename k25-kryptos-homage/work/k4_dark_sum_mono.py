import sys; sys.path.insert(0, 'work')
from k25lib import *
from ngram import *
x = [AZ.index(c) for c in K4D]
d = [(x[i] + x[i-1]) % 26 for i in range(1, len(x))]
sc, key = solve_mono(d, restarts=12, iters=6000)
pt = ''.join(AZ[key[v]] for v in d)
open('results/k4_dark_sum_mono.txt', 'w').write(f'{sc:.3f}\n{pt}\n' + ''.join(AZ[key[i]] for i in range(26)) + '\n')
print('score/quadgram', round(sc, 3))
