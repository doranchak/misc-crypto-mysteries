import sys,itertools
sys.path.insert(0,'/Users/doranchak/projects/github/misc-crypto-mysteries/crack-this-code-for-a-treat/work')
from qg import score
L2="EECDRTEACOTOACSUNNAUTTRLOOSEUSXFCNSYHTEEYTCTAO";L3="TVAOMNUSEHTPEENHEETSSWTRUNGEGHIWEDLETOOISOAOCL"
texts={'L2':L2,'L3':L3,'L23':L2+L3}
out=[]
for name,t in texts.items():
    for p in range(2,9):
        nb=len(t)//p
        best=[]
        for perm in itertools.permutations(range(p)):
            s=''.join(t[b*p+perm[j]] for b in range(nb) for j in range(p))+t[nb*p:]
            best.append((score(s)/(len(s)-3),perm,s))
        best.sort(reverse=True)
        for b in best[:3]: out.append((b[0],name,p,b[1],b[2]))
        print(name,p,round(best[0][0],3),best[0][1])
out.sort(reverse=True)
with open('/Users/doranchak/projects/github/misc-crypto-mysteries/crack-this-code-for-a-treat/results/blockperm.txt','w') as f:
    for o in out: f.write(f'{o[0]:.3f} {o[1]} p={o[2]} {o[3]} {o[4]}\n')
