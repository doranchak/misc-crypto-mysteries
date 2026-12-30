# Decompose each glyph into top half + bottom half symbols; write cipher for the solver.
import sys, json
order=sys.argv[1]; curved=sys.argv[2]; out=sys.argv[3]
H={'/':('UR','DL'),'\\':('UL','DR'),'|':('U','D'),'X':('V','A'),'<':('UR','DR'),'>':('UL','DL'),
   'Y':('V','D'),'|/':('U','DL'),'|\\':('U','DR'),'\\|':('UL','D'),'/|':('UR','D'),'[':('HR','BR'),
   'c':('HR',None),'L':(None,'BR'),'J':(None,'BL'),'r':(None,'RH'),'k':('K',None),'g':('LOOP','GB'),
   'O':('RING','DR'),'|_':(None,'D')}
if curved=='sep': H.update({')':('Uc','DLc'),'(':('ULc','DRc')})
else: H.update({')':('U','DL'),'(':('UL','DR')})
seq=[]
for ln in open('trans_v1.txt'):
    p=ln.split()
    if len(p)<3: continue
    for q in p[2:]:
        g=q.rsplit('@',1)[0]
        if g in ('.','o'): continue
        t,b=H[g]; parts=[('T'+t) if t else None,('B'+b) if b else None]
        if order=='bt': parts=parts[::-1]
        seq+= [x for x in parts if x]
ids={}
nums=[ids.setdefault(s,len(ids)+1) for s in seq]
open(out,'w').write(' '.join(map(str,nums))+'\n')
json.dump(ids,open(out+'.syms.json','w'))
import collections
c=collections.Counter(seq); n=len(seq)
print(out,n,'symbols',len(ids),'IC %.4f'%(sum(v*(v-1) for v in c.values())/(n*(n-1))))
