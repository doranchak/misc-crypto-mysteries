import math,sys
W={}
for line in open('/private/tmp/claude-501/s/698599058578/scratchpad/lw/dl/count_1w.txt'):
    w,c=line.split(); W[w.upper()]=int(c)
    if len(W)>120000: break
T=sum(W.values())
def lp(w): return math.log10(W[w]/T) if w in W else -10-2*len(w)
def seg(s):
    best=[(0,0)]*(len(s)+1); best[0]=(0.0,0)
    for i in range(1,len(s)+1):
        best[i]=max((best[j][0]+lp(s[j:i]),j) for j in range(max(0,i-20),i))
    out=[];i=len(s)
    while i>0: j=best[i][1]; out.append(s[j:i]); i=j
    return out[::-1]
s=open(sys.argv[1]).read().strip()
ws=seg(s)
unk=[(i,len(w)) for i,w in enumerate(ws) if w not in W]
print('words',len(ws),'unknown tokens (index,len):',unk)
open(sys.argv[2],'w').write(' '.join(ws)+'\n')
