from pathlib import Path
D = Path(__file__).resolve().parent.parent
import os
rows=[l.split() for l in open(D/'transcription_numbers.txt').read().split('\n') if l.strip()]
G=[[int(x) for x in r] for r in rows]; N=25
def spiral(G,cw=True):
    top,bot,l,r=0,N-1,0,N-1; out=[]
    while top<=bot and l<=r:
        for c in range(l,r+1): out.append((top,c))
        for rr in range(top+1,bot+1): out.append((rr,r))
        if top<bot:
            for c in range(r-1,l-1,-1): out.append((bot,c))
        if l<r:
            for rr in range(bot-1,top,-1): out.append((rr,l))
        top+=1;bot-=1;l+=1;r-=1
    if not cw: out=[(c,r) for r,c in out]
    return out
R={}
R['rows']=[(r,c) for r in range(N) for c in range(N)]
R['cols']=[(r,c) for c in range(N) for r in range(N)]
R['rowsRL']=[(r,N-1-c) for r in range(N) for c in range(N)]
R['colsBT']=[(N-1-r,c) for c in range(N) for r in range(N)]
R['rboust']=[(r,c if r%2==0 else N-1-c) for r in range(N) for c in range(N)]
R['cboust']=[(r if c%2==0 else N-1-r,c) for c in range(N) for r in range(N)]
R['diag']=[(r,d-r) for d in range(2*N-1) for r in range(N) if 0<=d-r<N]
R['adiag']=[(r,N-1-(d-r)) for d in range(2*N-1) for r in range(N) if 0<=d-r<N]
R['dboust']=[]
for d in range(2*N-1):
    cells=[(r,d-r) for r in range(N) if 0<=d-r<N]
    R['dboust']+= cells if d%2 else cells[::-1]
R['spiralcw']=spiral(G,True)
R['spiralccw']=spiral(G,False)
R['spiralin_out']=spiral(G,True)[::-1]
# Z340-style period transposition of row reading
for p in [2,3,4,6,7,8,9,11,12,13,14,16,17,18,19,21,22,23,24,26,27,29]:
    R[f'per{p}']=[divmod((i*p)%625,25) for i in range(625)]
# knight-like diagonal wrap: (r+i, c+i*k) 
for k in [1,2,3,4]:
    R[f'wrapdiag{k}']=[((i%25)%25, (i//25 + k*(i%25))%25) for i in range(625)]
RD=D/'work/rd'; os.makedirs(RD,exist_ok=True)
for name,cells in list(R.items()):
    assert len(set(cells))==625, name
    seq=[G[r][c] for r,c in cells]
    open(RD/f'{name}.txt','w').write(' '.join(map(str,seq))+'\n')
    open(RD/f'{name}_rev.txt','w').write(' '.join(map(str,seq[::-1]))+'\n')
print(len(R)*2)
