import random, sys
from common import LINES
def pairs(l): return [l[i:i+2] for i in range(0,len(l),2)]
# real cipher -> letters by first appearance
seq=[p for l in LINES for p in pairs(l)]
m={}
for p in seq: m.setdefault(p, chr(65+len(m)))
open('real.txt','w').write(''.join(m[p] for p in seq)+'\n')
V=set('AEIOU')
def enc(pt, seed):
    rnd=random.Random(seed)
    out=[]; m={}
    for i,c in enumerate(pt):
        if c==' ':
            t=('V' if pt[i-1] in V else 'C')+('V' if pt[i+1] in V else 'C')
            k='_'+t
        else: k=c
        m.setdefault(k,None); out.append(k)
    keys=list(m); rnd.shuffle(keys); lab={k:chr(65+i) for i,k in enumerate(keys)}
    return ''.join(lab[k] for k in out), len(keys)
ctls=["THIS IS A SHORT TEST MESSAGE WRITTEN TO CHECK IF THE SOLVER CAN READ MY CODE",
      "I WANT TO KNOW HOW EASY THIS CODE IS TO SOLVE AND HOW I CAN MAKE IT HARDER",
      "HELLO MY NAME IS JOHN AND I LIVE IN A SMALL TOWN NEAR THE SEA WITH MY CAT"]
for i,c in enumerate(ctls):
    e,n=enc(c,i); open(f'ctl{i}.txt','w').write(e+'\n'); print(i,len(c),n)
