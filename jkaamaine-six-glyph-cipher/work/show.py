from common import LINES
def pairs(l): return [l[i:i+2] for i in range(0,len(l),2)]
seq=[]; lines=[]
for i,l in enumerate(LINES):
    p=pairs(l)
    if i%2==1: p=p[::-1]
    lines.append(p); seq+=p
m={}
for p in seq: m.setdefault(p, chr(65+len(m)))
key="if_yo_realwntkhu_dmbs_"
dec={p:key[ord(c)-65] for p,c in m.items()}
for p in lines:
    print(' '.join(p)); print(' '.join(' '+dec[q] for q in p))
import collections
c=collections.Counter(seq)
for p,ch in sorted(dec.items(), key=lambda x:x[1]): print(p, ch, c[p])
