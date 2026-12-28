import sys,itertools
sys.path.insert(0,'/Users/doranchak/projects/github/misc-crypto-mysteries/crack-this-code-for-a-treat/work')
from qg import score
L2="EECDRTEACOTOACSUNNAUTTRLOOSEUSXFCNSYHTEEYTCTAO";L3="TVAOMNUSEHTPEENHEETSSWTRUNGEGHIWEDLETOOISOAOCL"
res=[]
def go(name,segs):
    k=len(segs)
    for perm in itertools.permutations(range(k)):
        for rev in itertools.product((0,1),repeat=k):
            ss=[segs[perm[i]][::-1] if rev[i] else segs[perm[i]] for i in range(k)]
            m=max(len(s) for s in ss)
            p=''.join(s[j] for j in range(m) for s in ss if j<len(s))
            res.append((score(p)/(len(p)-3),name,perm,rev,p))
go('L2|L3',[L2,L3])
go('L2 halves',[L2[:23],L2[23:]]); go('L3 halves',[L3[:23],L3[23:]])
go('4x23',[L2[:23],L2[23:],L3[:23],L3[23:]])
for k in (3,5,6,7,8):
    pass
res.sort(reverse=True)
for r in res[:10]: print(f'{r[0]:.3f} {r[1]} {r[2]} {r[3]}')
