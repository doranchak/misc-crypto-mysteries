import sys, json
fn=sys.argv[1]; out=sys.argv[2]; mode=sys.argv[3]; dia=set(sys.argv[4].split(','))
syms=[]; seq=[]; text=[]
for ln in open(fn):
    p=ln.split()
    if len(p)<3: continue
    t=[q.rsplit('@',1)[0] for q in p[2:] if q.rsplit('@',1)[0] not in '.o']
    res=[]
    if mode=='DM2MD':   # diacritics written before main glyph -> read after it
        pend=[]
        for a in t:
            if a in dia: pend.append(a)
            else: res+= [a]+pend; pend=[]
        res+=pend
    elif mode=='MD2DM':  # diacritics written after main -> read before it
        cur=None; buf=[]
        groups=[]
        for a in t:
            if a in dia and groups: groups[-1][1].append(a)
            elif a in dia: groups.append((None,[a]))
            else: groups.append((a,[]))
        for m,d in groups: res+= d+([m] if m else [])
    text.append(res)
    for a in res:
        if a not in syms: syms.append(a)
        seq.append(syms.index(a))
open(out,'w').write(' '.join(str(x+1) for x in seq)+'\n'); json.dump(syms,open(out+'.syms.json','w'))
print(len(seq),len(syms))
