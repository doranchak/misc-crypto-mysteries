import sys, json, collections
E=json.load(open(sys.argv[1])); thr=float(sys.argv[2])
# vertex key: (k,m) ; edges: 90: (k,m)->(k,m+1); 30: (k,m)->(k+1, m') where y decreases a/2; 150: (k,m)->(k+1,m'') y increases a/2
def nxt(k,m,th):
    if th==90: return (k,m+1)
    # y index: y = m + (k%2)/2 in units of a
    yy = m + (k%2)/2 + (-0.5 if th==30 else 0.5)
    k2=k+1; m2 = yy-(k2%2)/2
    return (k2,int(round(m2)))
present={}
allE={}
for e in E:
    key=(e['k'],e['m'],e['th']); allE[key]=e
    if e['med']>thr: present[key]=e
runs=[]
for (k,m,th) in present:
    # start of run if predecessor not present
    # predecessor: vertex p such that nxt(p,th)==(k,m)
    pred=None
    for (k2,m2,t2) in [(k,m-1,90)] if th==90 else [(k-1,mm,th) for mm in range(m-2,m+3)]:
        if t2==th and nxt(k2,m2,th)==(k,m): pred=(k2,m2,th)
    if pred in present: continue
    L=0; cur=(k,m); 
    while (cur[0],cur[1],th) in present:
        L+=1; cur=nxt(cur[0],cur[1],th)
    # is run clipped at border? check if predecessor/after edge exists in lattice sample
    clipped = (pred not in allE) or ((cur[0],cur[1],th) not in allE)
    runs.append(dict(start=(k,m),th=th,L=L,clipped=clipped))
json.dump(runs,open(sys.argv[3],'w'))
c=collections.Counter((r['L']) for r in runs if not r['clipped'])
print('unclipped runs',sum(c.values()),sorted(c.items()))
c2=collections.Counter((r['L']) for r in runs if r['clipped'])
print('clipped runs',sum(c2.values()),sorted(c2.items()))
for th in (90,30,150):
    c=collections.Counter((r['L']) for r in runs if not r['clipped'] and r['th']==th); print(th,sorted(c.items()))
