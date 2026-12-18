import sys,random,math; sys.path.insert(0,'/private/tmp/claude-501/s/845569979731/scratchpad/work')
from score import sc
from multiprocessing import Pool
rows=open('/private/tmp/claude-501/s/845569979731/scratchpad/work/ct.txt').read().split()
RR=''.join(rows); CC=''.join(r[c] for c in range(26) for r in rows)
n=286
def dec_col(ct,key):
    W=len(key); H=-(-n//W); full=n%W or W
    lens=[H if c<full else H-1 for c in range(W)]
    cols=[None]*W; pos=0
    for c in key:
        cols[c]=ct[pos:pos+lens[c]]; pos+=lens[c]
    return ''.join(cols[c][r] for r in range(H) for c in range(W) if r<lens[c])
def enc_col(ct,key):
    W=len(key); return ''.join(ct[c::W] for c in key)
def run(args):
    W,mode,src,seed=args
    random.seed(seed)
    ct=RR if src=='R' else CC
    g=dec_col if mode=='dec' else enc_col
    f=lambda c,k: g(g(c,k),k)
    best=(-99,None)
    for rs in range(6):
        k=list(range(W)); random.shuffle(k); cur=sc(f(ct,k)); T=0.6
        for it in range(25000):
            k2=k[:]; m=random.random()
            if m<0.4:
                i,j=random.sample(range(W),2); k2[i],k2[j]=k2[j],k2[i]
            elif m<0.7:
                i,j=sorted(random.sample(range(W+1),2)); seg=k2[i:j]; k2=k2[:i]+k2[j:]; p=random.randrange(len(k2)+1); k2=k2[:p]+seg+k2[p:]
            elif m<0.85:
                i,j=sorted(random.sample(range(W+1),2)); k2[i:j]=k2[i:j][::-1]
            else:
                s=random.randrange(1,W); k2=k2[s:]+k2[:s]
            t=f(ct,k2); v=max(sc(t),sc(t[::-1]))
            if v>cur or random.random()<math.exp((v-cur)/T*50): k,cur=k2,v
            T=max(0.02,T*0.9997)
            if cur>best[0]: best=(cur,k[:])
    return (best[0],W,mode,src,f(ct,best[1])[:100],best[1])
if __name__=='__main__':
    jobs=[(W,m,s,W*7+len(m)) for W in range(5,31) for m in ('dec','enc') for s in ('R',)]
    with Pool(14) as p:
        for r in p.imap_unordered(run,jobs):
            print(round(r[0],3),r[1],r[2],r[3],r[4],flush=True)
