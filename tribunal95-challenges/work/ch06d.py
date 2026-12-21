import sys; sys.path.insert(0, sys.argv[1])
from common import qscore
from routes import routes
s = 'HFAOLHCIHWYAHTELACSGNFSAREHTTSIIETEFIDSHEHTXCIFCESGRGNPASETLTIEIEINARIASEHEDROLEONWTWIENSNTFROMCDLOANUMERIEYBEUSEDONC'
n = len(s); res = []
for R in (3, 9, 13, 39):
    C = n // R
    rt = routes(R, C)
    for wa, wo in rt.items():
        g = dict(zip(wo, s))
        for ra, ro in rt.items():
            if wa == ra: continue
            out = ''.join(g[p] for p in ro)
            res.append((qscore(out), R, C, wa, ra, out))
res.sort(reverse=True)
for x in res[:8]: print(round(x[0], 3), x[1:5], x[5])
