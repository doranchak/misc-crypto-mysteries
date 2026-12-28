import sys,json,numpy as np,collections
S=json.load(open(sys.argv[1])); cap=float(sys.argv[2]) if len(sys.argv)>2 else 0.07
out=[]
for s in S:
    us=s['us']+cap; ue=s['ue']-cap
    s['s2']=round(us*2)/2; s['e2']=round(ue*2)/2
    s['L']=s['e2']-s['s2']
    out.append(s)
json.dump(out,open(sys.argv[1].replace('.json','_snap.json'),'w'))
cl=[s for s in out if not s['cs'] and not s['ce']]
print('lengths',sorted(collections.Counter(s['L'] for s in cl).items()))
# phase mod 1.5 by line
by=collections.defaultdict(list)
for s in out:
    if not s['cs']: by[(s['th'],s['line'])].append(round((s['s2'])%1.5,2))
    if not s['ce']: by[(s['th'],s['line'])].append(round((s['e2'])%1.5,2))
mixed=0
for k in sorted(by):
    c=collections.Counter(by[k])
    if len(c)>1: mixed+=1
    print(k,dict(c))
print('lines with mixed phase',mixed,'of',len(by))
