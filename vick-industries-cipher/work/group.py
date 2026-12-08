import numpy as np, pickle, collections
ccs,reps=pickle.load(open('work/ccs_cl.pkl','rb'))
N=len(ccs)
for d in ccs:
    d['cy']=(d['y0']+d['y1'])/2; d['cx']=(d['x0']+d['x1'])/2
    d['colx']=int((d['cx']-59)//297.5)
# neighbor pairs
pairs=[]
bypage=collections.defaultdict(list)
for i,d in enumerate(ccs): bypage[d['page']].append(i)
def gap(a,b):
    gx=max(0,max(a['x0'],b['x0'])-min(a['x1'],b['x1']))
    gy=max(0,max(a['y0'],b['y0'])-min(a['y1'],b['y1']))
    return max(gx,gy)
Q=4
for p,idx in bypage.items():
    for ii in range(len(idx)):
        for jj in range(ii+1,len(idx)):
            a=ccs[idx[ii]];b=ccs[idx[jj]]
            if abs(a['cy']-b['cy'])>260 or abs(a['cx']-b['cx'])>220: continue
            if gap(a,b)>60: continue
            i,j=idx[ii],idx[jj]
            if (a['cl'],a['cy'],a['cx'])>(b['cl'],b['cy'],b['cx']): i,j=j,i
            A=ccs[i];B=ccs[j]
            pairs.append((i,j,(A['cl'],B['cl'],round((B['y0']-A['y0'])/Q),round((B['x0']-A['x0'])/Q))))
kc=collections.Counter(k for i,j,k in pairs)
# also tolerate +-1 quantization: merge counts of neighboring offsets
def cnt(k):
    a,b,dy,dx=k
    return sum(kc.get((a,b,dy+u,dx+v),0) for u in (-1,0,1) for v in (-1,0,1))
par=list(range(N))
def f(x):
    while par[x]!=x: par[x]=par[par[x]]; x=par[x]
    return x
clc=collections.Counter(d['cl'] for d in ccs)
TH=3
links=0
for i,j,k in pairs:
    c=cnt(k)
    if c>=TH:
        par[f(i)]=f(j); links+=1
groups=collections.defaultdict(list)
for i in range(N): groups[f(i)].append(i)
print('pairs',len(pairs),'links',links,'groups',len(groups))
sizes=collections.Counter(len(v) for v in groups.values())
print(sorted(sizes.items()))
# signature of group
def sig(g):
    g=sorted(g,key=lambda i:(ccs[i]['y0'],ccs[i]['x0']))
    y0=min(ccs[i]['y0'] for i in g); x0=min(ccs[i]['x0'] for i in g)
    return tuple(sorted((ccs[i]['cl'],round((ccs[i]['y0']-y0)/6),round((ccs[i]['x0']-x0)/6)) for i in g))
sigs=collections.Counter(sig(g) for g in groups.values())
print('distinct group sigs',len(sigs))
pickle.dump(dict(groups=dict(groups)),open('work/groups.pkl','wb'))
