import sys, itertools; sys.path.insert(0,'.')
from common import *
FZ=np.load('F5zq.npy')
def solve(start,L,known,win_end,top=5):
    # known: dict idx->letter value
    free=[j for j in range(L) if j not in known]
    G=np.array(list(itertools.product(range(26),repeat=len(free))),dtype=np.int64) if free else np.zeros((1,0),dtype=np.int64)
    key=np.zeros((len(G),L),dtype=np.int64)
    for j,v in known.items(): key[:,j]=v
    for t,j in enumerate(free): key[:,j]=G[:,t]
    pos=np.arange(start,win_end); seg=A[start:win_end]; col=(pos-start)%L
    sc=np.empty(len(G),dtype=np.float32); CH=100000
    for c in range(0,len(G),CH):
        P=(seg[None,:]-key[c:c+CH][:,col])%26
        k=(((P[:,:-4]*26+P[:,1:-3])*26+P[:,2:-2])*26+P[:,3:-1])*26+P[:,4:]
        sc[c:c+CH]=FZ[k].mean(1)
    o=np.argsort(-sc)[:top]
    return [(float(sc[i]),''.join(chr(x+65) for x in key[i])) for i in o]
if __name__=='__main__':
    res=[]
    for L in range(6,11):
        for t in range(1,L-4):
            start=308-t
            known={t+i:ord(c)-65 for i,c in enumerate('DEATH')}
            r=solve(start,L,known,min(448,start+36))
            res.append((r[0][0],L,start,r[0][1]))
    res.sort(reverse=True)
    for r in res[:10]: print(round(r[0],1),r[1:])
