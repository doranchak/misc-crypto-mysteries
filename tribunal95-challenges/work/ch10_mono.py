import sys; sys.path.insert(0, sys.argv[1])
from ch10_transcription import GRID
from monosolve import solve
from routes import routes
rt = routes(9, 9)
for name in ['rows', 'cols', 'boustro_r', 'sp_tl_cw_in', 'rows_rev']:
    seq = [GRID[r][c][0] for r, c in rt[name]]
    sc, pt, key = solve(seq, iters=15000, restarts=8)
    print(name, round(sc, 3), pt)
