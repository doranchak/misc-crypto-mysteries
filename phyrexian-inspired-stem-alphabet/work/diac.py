import sys, json, collections
fn=sys.argv[1]; out=sys.argv[2]; mode=sys.argv[3]; dia=set(sys.argv[4].split(','))
syms=[]; seq=[]; units_all=[]
for ln in open(fn):
    p=ln.split()
    if len(p)<3: continue
    t=[q.rsplit('@',1)[0] for q in p[2:] if q.rsplit('@',1)[0] not in '.o']
    units=[]
    if mode=='prev':
        for a in t:
            if a in dia and units: units[-1]=units[-1]+'+'+a
            else: units.append(a)
    else:
        pend=[]
        for a in t:
            if a in dia: pend.append(a)
            else: units.append('+'.join(pend+[a])); pend=[]
        if pend: units.append('+'.join(pend))
    units_all+=units
    for u in units:
        if u not in syms: syms.append(u)
        seq.append(syms.index(u))
open(out,'w').write(' '.join(str(x+1) for x in seq)+'\n'); json.dump(syms,open(out+'.syms.json','w'))
c=collections.Counter(units_all)
print(len(seq),len(syms)); print(c.most_common(40))
