import itertools, sys, os
from common import LINES
MIR = str.maketrans("LJGT","JLTG"); FLIP = str.maketrans("LJGT","GTLJ"); ROT = str.maketrans("LJGT","TGJL")
def pairs(l): return [l[i:i+2] for i in range(0,len(l),2)]
V={
 'id': lambda l: pairs(l),
 'rev': lambda l: pairs(l[::-1]),
 'swap': lambda l: [p[::-1] for p in pairs(l)],
 'revpairs': lambda l: pairs(l)[::-1],
 'mir': lambda l: pairs(l[::-1].translate(MIR)),
 'mironly': lambda l: pairs(l.translate(MIR)),
 'flip': lambda l: pairs(l.translate(FLIP)),
 'rot': lambda l: pairs(l[::-1].translate(ROT)),
}
def build(combo):
    seq=[]
    for l,v in zip(LINES,combo): seq+=V[v](l)
    m={}
    for p in seq: m.setdefault(p, chr(65+len(m)))
    return ''.join(m[p] for p in seq), len(m)
out=sys.argv[1]
combos=set(itertools.product(['id','rev','swap','revpairs'],repeat=5))
for a,b in itertools.product(V.keys(),repeat=2):
    combos.add((a,b,a,b,a))
for c in sorted(combos):
    s,n=build(c)
    if n>36: continue
    open(os.path.join(out,'-'.join(c)+'.txt'),'w').write(s+'\n')
print(len(combos))
