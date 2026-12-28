import sys,json
E=json.load(open(sys.argv[1])); thr=22
def ax(k,m): return (k, m+(k%2+k)//2)
P=set(); A=set()
for e in E:
    i,j=ax(e['k'],e['m']); A.add((i,j,e['th']))
    if e['med']>thr: P.add((i,j,e['th']))
for di,dj in [(0,3),(0,6),(8,1),(8,4),(8,-2),(4,2),(4,5),(4,-1),(8,7),(16,8),(0,1),(0,2)]:
    both=tot=0
    for (i,j,t) in A:
        u=(i+di,j+dj,t)
        if u in A:
            tot+=1; both+=((i,j,t) in P)==(u in P)
    print(di,dj,round(both/tot,3),tot)
