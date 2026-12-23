"""IC of lagged differences (ciphertext-autokey test) and cross-stream differences for K4."""
import sys; sys.path.insert(0, 'work')
from k25lib import *
from collections import Counter
def ic(s):
    c = Counter(s); n = len(s); return sum(v*(v-1) for v in c.values())/(n*(n-1))*26
alphas = {'std': AZ, 'UNMASKED': keyed('UNMASKED'), 'KRYPTOS': keyed('KRYPTOS')}
rows = []
for an, A in alphas.items():
    for sn, s in [('dark', K4D), ('pale', K4P), ('K4', K4)]:
        for lag in range(1, 21):
            for op in ('sub', 'add', 'rsub'):
                x = [A.index(c) for c in s]
                if op == 'sub': d = [(x[i] - x[i-lag]) % 26 for i in range(lag, len(x))]
                elif op == 'add': d = [(x[i] + x[i-lag]) % 26 for i in range(lag, len(x))]
                else: d = [(x[i-lag] - x[i]) % 26 for i in range(lag, len(x))]
                rows.append((ic(d), an, sn, lag, op))
    # cross-stream
    xd = [A.index(c) for c in K4D]; xp = [A.index(c) for c in K4P]
    for sh in range(-5, 6):
        pairs = [(xd[i], xp[i+sh]) for i in range(162) if 0 <= i+sh < 162]
        for op, f in [('D-P', lambda a, b: (a-b) % 26), ('D+P', lambda a, b: (a+b) % 26)]:
            rows.append((ic([f(a, b) for a, b in pairs]), an, 'cross', sh, op))
rows.sort(reverse=True)
with open('results/k4_autokey_ic.txt', 'w') as f:
    for r in rows: f.write('%.3f %s %s %s %s\n' % r)
for r in rows[:15]: print('%.3f %s %s %s %s' % r)
print('expected English ~1.73, random 1.00; n tests', len(rows))
