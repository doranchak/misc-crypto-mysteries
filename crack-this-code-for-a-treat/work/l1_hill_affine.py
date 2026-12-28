import sys,math
sys.path.insert(0,'/Users/doranchak/projects/github/misc-crypto-mysteries/crack-this-code-for-a-treat/work')
from qg import _q,FLOOR
L1=[ord(c)-65 for c in "QDYGDUETYBKQIJDNQKVIEAUJOK"]
n=len(L1)
def sc(p): return sum(_q.get(p[i:i+4],FLOOR) for i in range(len(p)-3))/(len(p)-3)
res=[]
# affine decrypt p = a*(c-b)
for a in range(26):
    if math.gcd(a,26)!=1: continue
    for b in range(26):
        p=''.join(chr((a*(c-b))%26+65) for c in L1); res.append((sc(p),'affine',(a,b),p))
# hill 2x2 decryption matrices (directly enumerate decryption matrix)
for a in range(26):
  for b in range(26):
    for c in range(26):
      for d in range(26):
        det=(a*d-b*c)%26
        if math.gcd(det,26)!=1: continue
        out=[]
        for i in range(0,n,2):
            x,y=L1[i],L1[i+1]
            out.append((a*x+b*y)%26);out.append((c*x+d*y)%26)
        p=''.join(chr(v+65) for v in out)
        s=sc(p)
        if s>-4.9: res.append((s,'hill',(a,b,c,d),p))
res.sort(reverse=True)
with open('/Users/doranchak/projects/github/misc-crypto-mysteries/crack-this-code-for-a-treat/results/l1_hill_affine.txt','w') as f:
    for r in res[:200]: f.write(f'{r[0]:.3f} {r[1]} {r[2]} {r[3]}\n')
for r in res[:5]: print(round(r[0],3),r[1],r[2])
