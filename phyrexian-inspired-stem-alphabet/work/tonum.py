import sys, json
fn=sys.argv[1]; out=sys.argv[2]; merge=dict(m.split('=') for m in sys.argv[3:]) if len(sys.argv)>3 else {}
syms=[]; seq=[]
for ln in open(fn):
    p=ln.split()
    if len(p)<3: continue
    for t in p[2:]:
        a=t.rsplit('@',1)[0]
        if a in '.o': continue
        a=merge.get(a,a)
        if a not in syms: syms.append(a)
        seq.append(syms.index(a))
open(out,'w').write(' '.join(str(x+1) for x in seq)+'\n')
json.dump(syms,open(out+'.syms.json','w'))
print(len(seq),len(syms))
