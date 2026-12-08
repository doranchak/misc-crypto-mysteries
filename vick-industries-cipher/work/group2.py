import numpy as np, pickle, collections, sys
ccs,reps=pickle.load(open('work/ccs_cl.pkl','rb'))
N=len(ccs)
for d in ccs:
    d['cy']=(d['y0']+d['y1'])/2; d['cx']=(d['x0']+d['x1'])/2
bypage=collections.defaultdict(list)
for i,d in enumerate(ccs): bypage[d['page']].append(i)
def gap(a,b):
    gx=max(0,max(a['x0'],b['x0'])-min(a['x1'],b['x1']))
    gy=max(0,max(a['y0'],b['y0'])-min(a['y1'],b['y1']))
    return max(gx,gy)
Q=4;pairs=[]
for p,idx in bypage.items():
    for ii in range(len(idx)):
        for jj in range(ii+1,len(idx)):
            a=ccs[idx[ii]];b=ccs[idx[jj]]
            if abs(a['cy']-b['cy'])>300 or abs(a['cx']-b['cx'])>220: continue
            if gap(a,b)>60: continue
            i,j=idx[ii],idx[jj]
            if (a['cl'],a['cy'],a['cx'])>(b['cl'],b['cy'],b['cx']): i,j=j,i
            A=ccs[i];B=ccs[j]
            pairs.append((i,j,(A['cl'],B['cl'],round((B['y0']-A['y0'])/Q),round((B['x0']-A['x0'])/Q)),gap(A,B)))
kc=collections.Counter(k for i,j,k,g in pairs)
def cnt(k):
    a,b,dy,dx=k
    return sum(kc.get((a,b,dy+u,dx+v),0) for u in (-1,0,1) for v in (-1,0,1))
clc=collections.Counter(d['cl'] for d in ccs)
MINC=int(sys.argv[1]); RAT=float(sys.argv[2]); BIG=int(sys.argv[3])
par=list(range(N))
def f(x):
    while par[x]!=x: par[x]=par[par[x]]; x=par[x]
    return x
for i,j,k,g in pairs:
    c=cnt(k); r=c/min(clc[k[0]],clc[k[1]])
    if c>=MINC and (r>=RAT or c>=BIG):
        par[f(i)]=f(j)
groups=collections.defaultdict(list)
for i in range(N): groups[f(i)].append(i)
print('groups',len(groups),sorted(collections.Counter(len(v) for v in groups.values()).items()))
pickle.dump(dict(groups=dict(groups)),open(sys.argv[4],'wb'))
