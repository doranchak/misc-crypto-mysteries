import sys; sys.path.insert(0, sys.argv[1])
from common import qscore
from spiral import spiral_order
s = 'HFAOLHCIHWYAHTELACSGNFSAREHTTSIIETEFIDSHEHTXCIFCESGRGNPASETLTIEIEINARIASEHEDROLEONWTWIENSNTFROMCDLOANUMERIEYBEUSEDONC'
n = len(s); res = []
for R in range(2, n):
    if n % R: continue
    C = n // R
    rowmajor = [(r, c) for r in range(R) for c in range(C)]
    for st in ('tl', 'tr', 'br', 'bl'):
        for cw in (True, False):
            sp = spiral_order(R, C, st, cw)
            for inward in (True, False):
                spo = sp if inward else sp[::-1]
                # text written in spiral, read rows
                g = dict(zip(spo, s)); a = ''.join(g[p] for p in rowmajor)
                res.append((qscore(a), R, C, st, cw, inward, 'write-spiral', a))
                g = dict(zip(rowmajor, s)); b = ''.join(g[p] for p in spo)
                res.append((qscore(b), R, C, st, cw, inward, 'read-spiral', b))
res.sort(reverse=True)
for x in res[:5]: print(round(x[0], 3), x[1:7], x[7])
print('---')
for x in [r for r in res if r[1] in (9,13)][:6]: print(round(x[0], 3), x[1:7], x[7])
