import sys; sys.path.insert(0,'.')
from common import *
from psolve import solve
s=int(sys.argv[1]); L=int(sys.argv[2])
seg=A[s:s+L]
for m in range(3,13):
    sc,key=solve(seg,m,restarts=12)
    print(m,round(sc,3),''.join(chr(k+65) for k in key))
