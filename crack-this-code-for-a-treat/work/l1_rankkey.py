import sys,itertools
sys.path.insert(0,'/Users/doranchak/projects/github/misc-crypto-mysteries/crack-this-code-for-a-treat/work')
from qg import _q,FLOOR
L1=[ord(c)-65 for c in "QDYGDUETYBKQIJDNQKVIEAUJOK"]
n=len(L1)
def sc(p): return sum(_q.get(p[i:i+4],FLOOR) for i in range(n-3))/(n-3)
pats={'A':[2,4,0,5,1,6,3],'B':[4,2,6,1,5,0,3]}
res=[]
for pn,pat in pats.items():
    for combo in itertools.combinations(range(26),7):
        key=[combo[pat[i]] for i in range(7)]
        for m in (0,1,2):
            if m==0: p=''.join(chr((L1[i]-key[i%7])%26+65) for i in range(n))
            elif m==1: p=''.join(chr((key[i%7]-L1[i])%26+65) for i in range(n))
            else: p=''.join(chr((L1[i]+key[i%7])%26+65) for i in range(n))
            s=sc(p)
            if s>-5.0: res.append((s,pn,m,''.join(chr(k+65) for k in key),p))
res.sort(reverse=True)
with open('/Users/doranchak/projects/github/misc-crypto-mysteries/crack-this-code-for-a-treat/results/l1_rankkey.txt','w') as f:
    for r in res[:300]: f.write(f'{r[0]:.3f} {r[1]} {r[2]} {r[3]} {r[4]}\n')
for r in res[:10]: print(round(r[0],3),r[1],r[2],r[3])
