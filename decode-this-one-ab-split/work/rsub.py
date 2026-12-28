import lm, random, math, sys
from colsa import dec_columnar
from ct import A,B
A1=A.replace('\u241f','#')
Y=A1[:42]
rest=A1[42:]+B
Lc=[]; p=0
for h in [7]*7+[6]: Lc.append(rest[p:p+h]); p+=h
L=[''.join(c[r] for c in Lc if r<len(c)) for r in range(7)]
def assemble15(X):  # rows of 7, after L rows
    return ''.join(L[r]+(X[r*7:r*7+7] if r<6 else '') for r in range(7))
def sa(w,asm,iters=8000,restarts=6):
    best=(-99,None)
    for rs in range(restarts):
        key=list(range(w)); random.shuffle(key)
        f=lambda k: lm.score(asm(dec_columnar(Y,k)))
        cur=f(key); bk,bs=key[:],cur
        for it in range(iters):
            T=0.5*(1-it/iters)+1e-3
            k2=key[:]
            if random.random()<0.6:
                i,j=random.sample(range(w),2); k2[i],k2[j]=k2[j],k2[i]
            else:
                i,j=sorted(random.sample(range(w+1),2)); seg=k2[i:j]; del k2[i:j]; q=random.randint(0,len(k2)); k2[q:q]=seg
            s=f(k2)
            if s>cur or random.random()<math.exp((s-cur)/T*10):
                key,cur=k2,s
                if cur>bs: bk,bs=key[:],cur
        if bs>best[0]: best=(bs,bk)
    return best
for w in range(int(sys.argv[1]),int(sys.argv[2])):
    s,k=sa(w,assemble15)
    print(round(s,3),w,k,assemble15(dec_columnar(Y,k)),flush=True)
