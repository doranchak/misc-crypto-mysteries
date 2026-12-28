import sys,json,collections
E=json.load(open(sys.argv[1])); thr=22
def ax(k,m): return (k, m+(k%2+k)//2)
votes=collections.defaultdict(lambda:[0,0])
for e in E:
    i,j=ax(e['k'],e['m']); n=i//8; i0=i%8; j0=(j-n)%3
    votes[(i0,j0,e['th'])][e['med']>thr]+=1
tile={}
for key in sorted(votes):
    a,b=votes[key]; tile[key]=b>a
    print(key,'abs',a,'pres',b)
json.dump([list(k)+[v] for k,v in tile.items()],open('results/hint_tile.json','w'))
