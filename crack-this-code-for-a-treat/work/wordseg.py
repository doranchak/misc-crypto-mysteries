import math,sys
W={}
for i,line in enumerate(open('/private/tmp/claude-501/s/386591563603/scratchpad/t34/count_1w_top50k.txt')):
    w,c=line.split(); w=w.upper()
    if i>30000: break
    if len(w)==1 and w not in 'AI': continue
    W[w]=int(c)
tot=sum(W.values())
LP={w:math.log10(c/tot) for w,c in W.items()}
from collections import defaultdict
ANA=defaultdict(list)
for w in LP: ANA[''.join(sorted(w))].append(w)
def seg(s,mode):
    n=len(s);best=[(-1e9,None)]*(n+1);best[0]=(0,None)
    for i in range(1,n+1):
        for j in range(max(0,i-14),i):
            ch=s[j:i]
            if mode=='fwd': cand=[ch] if ch in LP else []
            elif mode=='rev': cand=[ch[::-1]] if ch[::-1] in LP else []
            else: cand=ANA.get(''.join(sorted(ch)),[])
            for w in cand:
                v=best[j][0]+LP[w]-3  # word penalty
                if v>best[i][0]: best[i]=(v,(j,w))
    if best[n][1] is None: return None
    out=[];i=n
    while i>0:
        j,w=best[i][1];out.append(w);i=j
    return best[n][0],out[::-1]
L2="EECDRTEACOTOACSUNNAUTTRLOOSEUSXFCNSYHTEEYTCTAO";L3="TVAOMNUSEHTPEENHEETSSWTRUNGEGHIWEDLETOOISOAOCL"
for name,t in [('L2',L2),('L3',L3),('L2r',L2[::-1]),('L3r',L3[::-1])]:
    for mode in ('fwd','rev','ana'):
        r=seg(t,mode)
        print(name,mode, None if r is None else (round(r[0],1),len(r[1]),' '.join(r[1]) if mode!='ana' else len(r[1])))
