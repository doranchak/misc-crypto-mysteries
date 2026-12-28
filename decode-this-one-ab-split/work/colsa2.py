import lm, random, math, sys
from colsa import dec_columnar, sa
from ct import A,B
A1=A.replace('\u241f','#')
random.seed(int(sys.argv[2]) if len(sys.argv)>2 else 1)
for name,C in [('A+B',A1+B),('B+A',B+A1)]:
    w=int(sys.argv[1])
    s,k=sa(C,w,iters=30000,restarts=10)
    print(round(s,3),name,w,k); print('   ',dec_columnar(C,k))
