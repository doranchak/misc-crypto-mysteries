# Align the token transcription to each line image by dynamic programming:
# boundaries prefer ink-free columns (above the underscore band); widths prefer per-type means (re-estimated iteratively).
import json, numpy as np
from PIL import Image
base='/Users/doranchak/projects/github/misc-crypto-mysteries/friend-journal-ligature-script/'
L={'8attcdwd157i1':[(11,41),(71,95),(120,150),(179,205),(229,259),(284,313),(338,368),(392,422),(447,476),(506,531),(556,586)],
   'kvc6qjwd157i1':[(10,45),(81,109),(139,174),(203,238),(267,303),(332,367),(401,445),(450,496),(525,560)]}
# kvc6 line 7/8 are separated by the stray vertical stroke; use tighter windows
L['kvc6qjwd157i1'][6]=(401,440); L['kvc6qjwd157i1'][7]=(452,496); L['8attcdwd157i1'][10]=(556,581)
tr={}; cur=None
for l in open(base+'results/transcription.txt'):
    l=l.strip()
    if not l or l.startswith('#'): continue
    if l.startswith('['): cur=l[1:-1]; tr[cur]=[]; continue
    tr[cur].append(l.split())
W0={'E':12,'A':11,'B':12,'D':11,'M':12,'F':13,'K':12,'H':9,'C':14,'L':17,'J':25,'O':14,'N':14,'R':13,'Y':20,'U':12,
    'S':18,'G':18,'W':15,'T':20,'I':20,'th':17,'er':14,'or':14,'ee':27,'ar':27,'ing':21,'ch':17,'sh':25,'oi':22,'V':25,'P':25,'Q':14,'_':15}
scale={'8attcdwd157i1':1.0,'kvc6qjwd157i1':1.2}
def profiles(A,y0,y1):
    sub=A[y0:y1]
    dark=(sub<185)
    strong=sub<110
    H=sub.shape[0]
    rs=strong.sum(1)
    cand=[r for r in range(H//2,H) if rs[r]>0.5*rs[H//2:].max()]
    b0=min(cand)
    up=dark[:b0-1].sum(0).astype(float)
    band=dark[b0-1:].sum(0).astype(float)
    return up,band
def align(n,li,toks,Wm):
    A=np.array(Image.open(base+'results/'+n+'_strip.png').convert('L')).astype(float)
    y0,y1=L[n][li]; y0=max(0,y0-4); y1=min(A.shape[0],y1+4)
    if n.startswith('kvc6') and li==7:
        A=A.copy(); A[440:488,119:127]=255
    up,band=profiles(A,y0,y1)
    ink=np.where((up+band)>0)[0]
    xs,xe=int(ink.min()),int(ink.max())+1
    N=len(toks); X=xe-xs
    s=X/sum(Wm.get(t,16) for t in toks)
    INF=1e18
    # dp[k][x]: min cost having placed first k tokens ending at boundary x (relative)
    dp=np.full((N+1,X+1),INF); bp=np.zeros((N+1,X+1),dtype=int)
    dp[0][0]=0
    cut=lambda x: up[xs+x-1] if 0<x<X else 0.0
    for k,t in enumerate(toks):
        mu=Wm.get(t,16)*s; sd=max(3.0,0.25*mu)
        lo=max(2,int(mu*0.45)); hi=int(mu*2.6)+4
        prev=np.where(dp[k]<INF)[0]
        for x0 in prev:
            base_c=dp[k][x0]
            for w in range(lo,hi+1):
                x1=x0+w
                if x1>X: break
                seg_up=up[xs+x0:xs+x1]
                c=((w-mu)/sd)**2 + 4.0*cut(x1)
                if t=='_': c+=0.5*seg_up.sum()   # underscore: no ink above band
                else:
                    if seg_up.sum()<5: c+=50
                if base_c+c<dp[k+1][x1]:
                    dp[k+1][x1]=base_c+c; bp[k+1][x1]=x0
    # end must be at X
    x=X; bounds=[X]
    for k in range(N,0,-1):
        x=bp[k][x]; bounds.append(x)
    bounds=bounds[::-1]
    return [(t,int(xs+bounds[i]),int(xs+bounds[i+1])) for i,t in enumerate(toks)], (int(y0),int(y1)), dp[N][X]
Wm=dict(W0)
for it in range(1):
    res={}; widths={}
    for n in tr:
        res[n]=[]
        for li,toks in enumerate(tr[n]):
            al,yy,cost=align(n,li,toks,Wm)
            res[n].append({'y0':yy[0],'y1':yy[1],'glyphs':al,'cost':float(cost)})
            pass
    print('iter',it,'total cost',round(sum(l['cost'] for n in res for l in res[n]),1), [ (n[:4],i+1) for n in res for i,l in enumerate(res[n]) if l['cost']>1e17])
json.dump({'widths':Wm,'lines':res},open(base+'results/alignment.json','w'),indent=0)
print({k:round(v,1) for k,v in Wm.items()})
