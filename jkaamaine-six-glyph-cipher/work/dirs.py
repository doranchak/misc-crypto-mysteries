import itertools, collections
from common import LINES
MIR = str.maketrans("LJGT","JLTG")   # left-right mirror
FLIP = str.maketrans("LJGT","GTLJ")  # up-down flip
ROT = str.maketrans("LJGT","TGJL")   # 180 rotation
def pairs(l): return [l[i:i+2] for i in range(0,len(l),2)]
def variants(l):
    return {'id':l,'rev':l[::-1],'mir':l[::-1].translate(MIR),'flip':l.translate(FLIP),'rot':l[::-1].translate(ROT),'mironly':l.translate(MIR)}
def ioc(seq):
    c=collections.Counter(seq); n=len(seq); return sum(v*(v-1) for v in c.values())/(n*(n-1))
res=[]
names=list(variants('ab').keys())
for combo in itertools.product(names, repeat=4):
    seq=pairs(LINES[0])
    for l,v in zip(LINES[1:],combo):
        seq+=pairs(variants(l)[v])
    res.append((len(set(seq)), -ioc(seq), combo))
res.sort()
for r in res[:15]: print(r[0], round(-r[1],4), r[2])
seq=[p for l in LINES for p in pairs(l)]
print('identity:', len(set(seq)), round(ioc(seq),4))
print(collections.Counter(seq).most_common())
