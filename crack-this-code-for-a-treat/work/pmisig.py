import random,numpy as np
exec(open('work/segpairs.py').read().split('L2="')[0])
L2="EECDRTEACOTOACSUNNAUTTRLOOSEUSXFCNSYHTEEYTCTAO";L3="TVAOMNUSEHTPEENHEETSSWTRUNGEGHIWEDLETOOISOAOCL"
t=L2+L3;n=len(t)
AL='ABCDEFGHIJKLMNOPQRSTUVWXYZ'
P=np.array([[pmi(a,c) for c in AL] for a in AL])
def best(s,LW):
    x=np.array([ord(ch)-65 for ch in s])
    M=P[x][:,x]  # M[i,j]=pmi(s[i],s[j])
    bestv=-9
    for d in range(-(n-1),n):
        if abs(d)<LW: continue
        diag=np.array([M[i,i+d] for i in range(max(0,-d),min(n,n-d))])
        if len(diag)<LW: continue
        c=np.convolve(diag,np.ones(LW)/LW,'valid')
        bestv=max(bestv,c.max())
    return bestv
for LW in (15,24):
    real=best(t,LW)
    random.seed(2);nulls=[]
    for k in range(400):
        l=list(t);random.shuffle(l);nulls.append(best(''.join(l),LW))
    nulls.sort()
    print(LW,'real',round(real,3),'null median',round(nulls[200],3),'95%',round(nulls[380],3),'99%',round(nulls[396],3),'p=',sum(v>=real for v in nulls)/400)
