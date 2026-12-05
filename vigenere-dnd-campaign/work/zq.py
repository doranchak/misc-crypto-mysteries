import sys; sys.path.insert(0,'.')
from common import *
words=set()
for f in ['/usr/share/dict/web2','/usr/share/dict/propernames']:
    for w in open(f):
        w=w.strip().upper()
        if w.isalpha() and 3<=len(w)<=13: words.add(w)
words|=set('LUFFY ZORO NAMI USOPP SANJI CHOPPER ROBIN FRANKY BROOK JINBE STRAWHAT ONEPIECE GRANDLINE TREASURES SUNNY MERRY GOLDROGER'.split())
F=6
idx={}
for w in words:
    ww=w*(F//len(w)+2)
    for r in range(len(w)):
        idx.setdefault(ww[r:r+F],set()).add(w)
n=len(CT); hits=[]
for i in range(n):
    for nz in range(2,6):
        for nq in range(2,5):
            if i+nz+nq>n: continue
            frag=''.join(chr((A[j]+1)%26+65) for j in range(i,i+nz))+''.join(chr((A[j]+10)%26+65) for j in range(i+nz,i+nz+nq))
            if len(frag)<F: continue
            ws=idx.get(frag[:F],set())
            # full check
            good=[w for w in ws if frag in w*(len(frag)//len(w)+3)]
            if good: hits.append((i,nz,nq,frag,sorted(good,key=len)[:8]))
for h in hits: print(h)
