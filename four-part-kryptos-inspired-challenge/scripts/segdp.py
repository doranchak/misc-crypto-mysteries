import sys, math, itertools
sys.path.insert(0,'/Users/doranchak/projects/github/misc-crypto-mysteries/four-part-kryptos-inspired-challenge')
from data import *
D=P2_NUM
eng=dict(zip("ETAOINSHRDLCUMWFGYPBVKJXQZ",[12.7,9.1,8.2,7.5,7.0,6.7,6.3,6.1,6.0,4.3,4.0,2.8,2.8,2.4,2.4,2.2,2.0,2.0,1.9,1.5,1.0,0.8,0.15,0.15,0.1,0.07]))
tot=sum(eng.values())
lp=[math.log(0.003)]*40
for ch,f in eng.items(): lp[ALPHA.index(ch)]=math.log(f/tot*0.97)
lp=[x-math.log(1/40) for x in lp]
def n_of(p): return 39 if p==39 else (28*(4-p))%39
def seg(S,rot,skip_front=3,verbose=False):
    # process from the end of D backwards. state: i = digits remaining (prefix length), j = tokens produced so far
    L=len(D)
    NEG=-1e18
    # dp[i][r] best score having consumed digits i..L-1 with token count % 6 == r
    dp=[[NEG]*6 for _ in range(L+1)]
    bp=[[None]*6 for _ in range(L+1)]
    dp[L][0]=0.0
    for i in range(L,0,-1):
        for r in range(6):
            cur=dp[i][r]
            if cur<=NEG/2: continue
            sh=S[(r+rot)%6]
            # single token
            d=D[i-1]; p=4*int(d)
            sc=cur+lp[n_of((p-sh)%39)]
            if sc>dp[i-1][(r+1)%6]: dp[i-1][(r+1)%6]=sc; bp[i-1][(r+1)%6]=(i,r,1)
            # double token
            if i>=2:
                t=D[i-2:i]
                if t[1] in '123' :
                    p=4*int(t[0])+int(t[1])
                    if p==39: nn=39
                    sc=cur+(lp[39] if p==39 else lp[n_of((p-sh)%39)])
                    if sc>dp[i-2][(r+1)%6]: dp[i-2][(r+1)%6]=sc; bp[i-2][(r+1)%6]=(i,r,2)
                if t=='04':
                    p=0; sc=cur+lp[n_of((p-sh)%39)]
                    if sc>dp[i-2][(r+1)%6]: dp[i-2][(r+1)%6]=sc; bp[i-2][(r+1)%6]=(i,r,2)
    # allow skipping up to skip_front digits at the start
    best=(NEG,None)
    for i in range(0,skip_front+1):
        for r in range(6):
            if dp[i][r]>best[0]: best=(dp[i][r],(i,r))
    # traceback
    i,r=best[1]; toks=[]
    while i<L:
        pi,pr,Ln=bp[i][r]
        toks.append((pi-Ln,Ln)); i,r=pi,pr
    toks.reverse()   # toks from front... actually traceback from front to end: reversed list is end->? 
    return best[0],toks,best[1]
if __name__=='__main__':
    S=(17,9,28,29,16,5)
    res=[]
    for rot in range(6):
        sc,toks,st=seg(S,rot)
        res.append((sc,rot))
        print(rot,round(sc,1),len(toks),flush=True)
