import sys,json,collections
E=json.load(open(sys.argv[1])); thr=22
def ax(k,m): return (k, m+(k%2+k)//2)
P=set(); A=set()
for e in E:
    i,j=ax(e['k'],e['m']); A.add((i,j,e['th']))
    if e['med']>thr: P.add((i,j,e['th']))
res=[]
for di in range(-12,13):
    for dj in range(-14,15):
        if di==0 and dj==0: continue
        both=0; tot=0
        for (i,j,t) in A:
            u=(i+di,j+dj,t)
            if u in A:
                tot+=1
                if ((i,j,t) in P)==(u in P): both+=1
        if tot>100: res.append((both/tot,di,dj,tot))
res.sort(reverse=True)
for r in res[:12]: print('%.3f di=%d dj=%d n=%d'%r)
