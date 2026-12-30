import sys, math, array, random, itertools
sys.path.insert(0,'/Users/doranchak/projects/github/misc-crypto-mysteries/four-part-kryptos-inspired-challenge')
from data import *
T=array.array('f'); T.frombytes(open('five.bin','rb').read())
D=P4_NUM; L=len(D)
KEY="SIMPLE"
eng=dict(zip("ETAOINSHRDLCUMWFGYPBVKJXQZ",[12.7,9.1,8.2,7.5,7.0,6.7,6.3,6.1,6.0,4.3,4.0,2.8,2.8,2.4,2.4,2.2,2.0,2.0,1.9,1.5,1.0,0.8,0.15,0.15,0.1,0.07]))
tot=sum(eng.values())
lp=[math.log(0.03/14)]*40
for ch,f in eng.items(): lp[ALPHA.index(ch)]=math.log(f/tot*0.97)
def u2n(u): return 39 if u==39 else (5*(u-1))%39
def tokval(t):
    if t=='04': return 0
    if len(t)==1: return int(t)
    r,c=int(t[0]),int(t[1]); return r+10*c
def valid(t): return len(t)==1 or t=='04' or t[1] in '123'
def spiral_var(W,H,corner,cw):
    seen=set(); order=[]
    r,c={0:(0,0),1:(0,W-1),2:(H-1,W-1),3:(H-1,0)}[corner]
    if cw: dl={0:[(0,1),(1,0),(0,-1),(-1,0)],1:[(1,0),(0,-1),(-1,0),(0,1)],2:[(0,-1),(-1,0),(0,1),(1,0)],3:[(-1,0),(0,1),(1,0),(0,-1)]}[corner]
    else: dl={0:[(1,0),(0,1),(-1,0),(0,-1)],1:[(0,-1),(1,0),(0,1),(-1,0)],2:[(-1,0),(0,-1),(1,0),(0,1)],3:[(0,1),(-1,0),(0,-1),(1,0)]}[corner]
    di=0
    for _ in range(W*H):
        order.append(r*W+c); seen.add((r,c))
        for t in range(2):
            dr,dc=dl[di%4]; nr,nc=r+dr,c+dc
            if 0<=nr<H and 0<=nc<W and (nr,nc) not in seen: break
            di+=1
        r,c=nr,nc
    return order
ORDER=spiral_var(5,8,2,False)
def decode(tokens,phase=0):
    return [u2n((tokval(t)-ALPHA.index(KEY[(i+phase)%6]))%40) for i,t in enumerate(tokens)]
def untrans(ns):
    out=[]
    for b in range(len(ns)//40):
        blk=ns[b*40:(b+1)*40]; out+=[blk[i] for i in ORDER]
    out+=ns[(len(ns)//40)*40:]
    return out
def score(ns):
    s=0
    for i in range(len(ns)-4):
        a,b,c,d,e=ns[i:i+5]
        if max(a,b,c,d,e)>=26: continue
        s+=T[(((a*26+b)*26+c)*26+d)*26+e]
    return s
def viterbi(phase):
    # tokens in D order, key index (i+phase)%6 for i-th token from start
    NEG=-1e18; n=6
    dp=[[NEG]*n for _ in range(L+1)]; bp=[[None]*n for _ in range(L+1)]
    dp[0][phase%6]=0
    for i in range(L):
        for r in range(n):
            cur=dp[i][r]
            if cur<=NEG/2: continue
            for ln in (1,2):
                if i+ln>L: continue
                t=D[i:i+ln]
                if not valid(t): continue
                s=cur+lp[u2n((tokval(t)-ALPHA.index(KEY[r]))%40)]
                nr=(r+1)%n
                if s>dp[i+ln][nr]: dp[i+ln][nr]=s; bp[i+ln][nr]=(i,r,ln)
    best=max(range(n),key=lambda r:dp[L][r]); i,r=L,best; toks=[]
    while i>0:
        pi,pr,ln=bp[i][r]; toks.append(D[pi:pi+ln]); i,r=pi,pr
    return toks[::-1]
def resplits(a,b):
    s=a+b; res=[]
    for k in (1,2):
        x,y=s[:k],s[k:]
        if 1<=len(y)<=2 and valid(x) and valid(y) and (x,y)!=(a,b): res.append((x,y))
    return res
best_overall=None
for phase in range(6):
    toks=viterbi(phase)
    cur=score(untrans(decode(toks,phase)))
    random.seed(phase)
    for rnd in range(25):
        improved=False; idxs=list(range(len(toks)-1)); random.shuffle(idxs)
        for i in idxs:
            for x,y in resplits(toks[i],toks[i+1]):
                old=(toks[i],toks[i+1]); toks[i],toks[i+1]=x,y
                s=score(untrans(decode(toks,phase)))
                if s>cur: cur=s; improved=True; break
                toks[i],toks[i+1]=old
        if not improved: break
    print('phase',phase,'tokens',len(toks),'score',int(cur),flush=True)
    if best_overall is None or cur>best_overall[0]: best_overall=(cur,phase,toks[:])
cur,phase,toks=best_overall
print(phase,int(cur))
print(''.join(ALPHA[x] for x in untrans(decode(toks,phase))))
open('p4_toks2.txt','w').write(str(phase)+'\n'+' '.join(toks))
