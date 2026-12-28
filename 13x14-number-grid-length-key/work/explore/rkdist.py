import json, collections, math, random
C=json.load(open('consts.json'))
G=[l.split() for l in open('grid.txt')]
R,W=14,13
def orders(G):
    yield 'rows',[G[i][j] for i in range(R) for j in range(W)]
    yield 'cols',[G[i][j] for j in range(W) for i in range(R)]
def skew(seq):
    c=collections.Counter(x for x in seq if x!='X'); N=sum(c.values())
    return sum((c.get(str(d),0)-N/10)**2/(N/10) for d in range(10))
def run(G):
    best=(0,)
    for on,seq in orders(G):
        for k,s in C.items():
            for off in range(0,300):
                for op in (0,1,2):
                    out=[]
                    for t,c in enumerate(seq):
                        if c=='X': continue
                        a=int(c); b=int(s[off+t])
                        out.append(str((a-b)%10 if op==0 else (a+b)%10 if op==1 else (b-a)%10))
                    sc=skew(out)
                    if sc>best[0]: best=(sc,on,k,off,op,''.join(out[:40]))
    return best
real=run(G)
print('real best chi2',real)
flat=[c for r in G for c in r if c!='X']
sims=[]
for t in range(6):
    random.shuffle(flat); it=iter(flat)
    H=[[('X' if G[i][j]=='X' else next(it)) for j in range(W)] for i in range(R)]
    sims.append(run(H)[0])
print('shuffled best chi2',sorted(round(s,1) for s in sims))
