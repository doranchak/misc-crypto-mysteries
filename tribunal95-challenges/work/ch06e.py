import sys; sys.path.insert(0, sys.argv[1])
from common import qscore
from routes import routes
s = 'HFAOLHCIHWYAHTELACSGNFSAREHTTSIIETEFIDSHEHTXCIFCESGRGNPASETLTIEIEINARIASEHEDROLEONWTWIENSNTFROMCDLOANUMERIEYBEUSEDONC'
n = len(s); res = []
for R in range(2, 60):
    for C in range(2, 60):
        if not (n <= R*C <= n+12): continue
        rt = routes(R, C)
        for wa, wo in rt.items():
            # write along route wa, cells beyond n empty; read along ra skipping empty
            for skipfirst in (False, True):
                cells = wo[R*C-n:] if skipfirst else wo[:n]
                g = dict(zip(cells, s))
                for ra, ro in rt.items():
                    if wa == ra: continue
                    out = ''.join(g[p] for p in ro if p in g)
                    res.append((qscore(out), R, C, wa, ra, skipfirst, out))
res.sort(reverse=True)
for x in res[:10]: print(round(x[0], 3), x[1:6], x[6])
