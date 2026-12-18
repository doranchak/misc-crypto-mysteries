import sys,random; sys.path.insert(0,'.')
from score import sc, CT
n=len(CT)
def dec_col(ct,key):
    W=len(key); H=-(-n//W); full=n%W or W
    lens=[H if c<full else H-1 for c in range(W)]
    cols=[None]*W; pos=0
    for c in key:  # key = order in which columns were read
        cols[c]=ct[pos:pos+lens[c]]; pos+=lens[c]
    return ''.join(cols[c][r] for r in range(H) for c in range(W) if r<lens[c])
def enc_col(pt,key):
    W=len(key)
    return ''.join(pt[c::W] for c in key)
def climb(W,f,iters=4000,restarts=8):
    best=(-99,None,None)
    for _ in range(restarts):
        k=list(range(W)); random.shuffle(k)
        cur=sc(f(CT,k))
        for it in range(iters):
            k2=k[:]
            if random.random()<0.5:
                i,j=random.sample(range(W),2); k2[i],k2[j]=k2[j],k2[i]
            else:
                i,j=sorted(random.sample(range(W+1),2)); seg=k2[i:j]; k2=k2[:i]+k2[j:]; p=random.randrange(len(k2)+1); k2=k2[:p]+seg+k2[p:]
            v=sc(f(CT,k2))
            if v>=cur: k,cur=k2,v
        if cur>best[0]: best=(cur,k,f(CT,k))
    return best
random.seed(1)
out=[]
for W in range(2,31):
    for name,f in (('dec',dec_col),('enc',enc_col)):
        b=climb(W,f,iters=1500 if W<8 else 3000,restarts=4)
        print(W,name,round(b[0],3),b[2][:90],flush=True)
