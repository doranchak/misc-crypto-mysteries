import json, itertools
C=json.load(open('consts.json'))
G=[l.split() for l in open('grid.txt')]
R,W=14,13
def orders():
    yield 'rows',[(i,j) for i in range(R) for j in range(W)]
    yield 'cols',[(i,j) for j in range(W) for i in range(R)]
    yield 'boustro',[(i,j if i%2==0 else W-1-j) for i in range(R) for j in range(W)]
    yield 'rows_rev',[(i,j) for i in range(R) for j in range(W)][::-1]
res=[]
for oname,order in orders():
    seq=[G[i][j] for i,j in order]
    for k,s in C.items():
        for off in range(0,600):
            for op in ('sub','add','ksub'):
                out=[]
                for t,c in enumerate(seq):
                    if c=='X': out.append('X'); continue
                    a=int(c); b=int(s[off+t])
                    v=(a-b)%10 if op=='sub' else (a+b)%10 if op=='add' else (b-a)%10
                    out.append(str(v))
                for ph in (0,1):
                    pairs=[out[t]+out[t+1] for t in range(ph,len(out)-1,2)]
                    ok=sum(1 for p in pairs if 'X' not in p and 1<=int(p)<=26)
                    res.append((ok/len(pairs),oname,k,off,op,ph))
                # also count fraction of 0 output
res.sort(reverse=True)
for r in res[:15]: print(r)
