from pathlib import Path
D = Path(__file__).resolve().parent.parent
import collections, random, math
rows=[l.split() for l in open(D/'transcription_numbers.txt').read().split('\n') if l.strip()]
G=[[int(x) for x in r] for r in rows]
N=25
def ic(seq):
    c=collections.Counter(seq); n=len(seq)
    return sum(v*(v-1) for v in c.values())/(n*(n-1))
def bigram_rep(seq):
    c=collections.Counter(zip(seq,seq[1:]))
    return sum(v-1 for v in c.values() if v>1)
def readings():
    R={}
    R['rows LR']=[G[r][c] for r in range(N) for c in range(N)]
    R['cols TB']=[G[r][c] for c in range(N) for r in range(N)]
    R['rows boustro']=[G[r][c if r%2==0 else N-1-c] for r in range(N) for c in range(N)]
    R['cols boustro']=[G[r if c%2==0 else N-1-r][c] for c in range(N) for r in range(N)]
    R['diag']=[G[r][d-r] for d in range(2*N-1) for r in range(N) if 0<=d-r<N]
    R['antidiag']=[G[r][N-1-(d-r)] for d in range(2*N-1) for r in range(N) if 0<=d-r<N]
    return R
seq=[x for r in G for x in r]
c=collections.Counter(seq)
print('symbols',len(c),'IC',round(ic(seq),5),'uniform68',round(1/68,5))
print('freq sorted',sorted(c.values(),reverse=True))
# doubles
hd=sum(G[r][c]==G[r][c+1] for r in range(N) for c in range(N-1))
vd=sum(G[r][c]==G[r+1][c] for r in range(N-1) for c in range(N))
print('horiz doubles',hd,'vert doubles',vd,'expected random',round(600*ic(seq),1))
# repeat-distance profile: within rows, distance d same symbol
for name,s in readings().items():
    print(f'{name:14s} bigram repeats {bigram_rep(s):3d}', ' close repeats d=1..8:',[sum(s[i]==s[i+d] for i in range(len(s)-d)) for d in range(1,9)])
# shuffle null for bigram repeats
random.seed(1)
br=[]
for _ in range(2000):
    s=seq[:]; random.shuffle(s); br.append(bigram_rep(s))
br.sort(); print('null bigram repeats mean',sum(br)/len(br),'5%',br[100],'95%',br[1900])
# per-row and per-col unique counts
print('unique per row',[len(set(r)) for r in G])
print('unique per col',[len(set(G[r][c] for r in range(N))) for c in range(N)])
