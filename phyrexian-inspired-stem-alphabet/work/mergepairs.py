import sys, json
fn=sys.argv[1]; out=sys.argv[2]; pairs=[tuple(p.split(',')) for p in sys.argv[3:]]
syms=[]; seq=[]
for ln in open(fn):
    p=ln.split()
    if len(p)<3: continue
    t=[q.rsplit('@',1)[0] for q in p[2:] if q.rsplit('@',1)[0] not in '.o']
    i=0; u=[]
    while i<len(t):
        if i+1<len(t) and (t[i],t[i+1]) in pairs: u.append(t[i]+t[i+1]); i+=2
        else: u.append(t[i]); i+=1
    for a in u:
        if a not in syms: syms.append(a)
        seq.append(syms.index(a))
open(out,'w').write(' '.join(str(x+1) for x in seq)+'\n'); json.dump(syms,open(out+'.syms.json','w'))
print(len(seq),len(syms))
