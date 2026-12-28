import sys,json,collections
E=json.load(open(sys.argv[1])); thr=22
def ax(k,m): return (k, m+(k%2+k)//2)
step={90:(0,1),30:(1,0),150:(1,1)}
allv=collections.Counter(); deg=collections.Counter()
for e in E:
    i,j=ax(e['k'],e['m']); di,dj=step[e['th']]
    allv[(i,j)]+=1; allv[(i+di,j+dj)]+=1
    if e['med']>thr: deg[(i,j)]+=1; deg[(i+di,j+dj)]+=1
# interior vertices: those with all 6 lattice edges sampled
inter=[v for v,c in allv.items() if c==6]
print('interior',len(inter), 'deg dist', sorted(collections.Counter(deg[v] for v in inter).items()))
