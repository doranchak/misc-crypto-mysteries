import lm, random, math, sys
from ct import A,B
A1=A.replace('\u241f','#')
def dec_columnar(C,key):
    # key: list of column indices in the order they were read out (ciphertext = col key[0], then key[1], ...)
    n=len(C); w=len(key); h=-(-n//w); full=n%w or w
    grid={}; idx=0
    for j in key:
        hh=h if j<full else h-1
        for r in range(hh): grid[(r,j)]=C[idx]; idx+=1
    return ''.join(grid[(r,j)] for r in range(h) for j in range(w) if (r,j) in grid)
def enc_columnar(P,key):
    n=len(P); w=len(key)
    return ''.join(P[r*w+j] for j in key for r in range(-(-n//w)) if r*w+j<n)
def sa(C,w,iters=20000,restarts=6):
    best=(-99,None)
    for rs in range(restarts):
        key=list(range(w)); random.shuffle(key)
        cur=lm.score(dec_columnar(C,key)); T0=0.5
        bk,bs=key[:],cur
        for it in range(iters):
            T=T0*(1-it/iters)+1e-3
            k2=key[:]
            m=random.random()
            if m<0.5:
                i,j=random.sample(range(w),2); k2[i],k2[j]=k2[j],k2[i]
            elif m<0.8:
                i,j=sorted(random.sample(range(w+1),2)); seg=k2[i:j]; del k2[i:j]; p=random.randint(0,len(k2)); k2[p:p]=seg
            else:
                s=random.randint(1,w-1); k2=k2[s:]+k2[:s]
            s=lm.score(dec_columnar(C,k2))
            if s>cur or random.random()<math.exp((s-cur)/T*len(C)/10):
                key,cur=k2,s
                if cur>bs: bk,bs=key[:],cur
        if bs>best[0]: best=(bs,bk)
    return best
if __name__=='__main__':
    out=[]
    for name,C in [('B+A',B+A1),('A+B',A1+B)]:
        for w in range(int(sys.argv[1]),int(sys.argv[2])):
            s,k=sa(C,w,iters=6000,restarts=4)
            out.append((s,name,w,k))
            print(round(s,3),name,w,k,flush=True)
    out.sort(reverse=True)
    s,name,w,k=out[0]
    C=B+A1 if name=='B+A' else A1+B
    print(dec_columnar(C,k))
