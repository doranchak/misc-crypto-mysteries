# Part 1: initials -> Vigenere decrypt with BEARSKIN; writes results/part1_solution.json
import sys,json; sys.path.insert(0,'.')
from common import *
parts=load_parts()
words=parts[0]; ct=''.join(w[0] for w in words).upper(); key='BEARSKIN'
pt=vdec(ct,key)
rows=[dict(i=i+1,word=w,c=ct[i],k=key[i%len(key)],p=pt[i]) for i,w in enumerate(words)]
out=dict(ciphertext=ct,key=key,plaintext=pt,quadgram_mean=qs(toidx(pt)),rows=rows,
         initials={'part%d'%(j+1):''.join(w[0] for w in p).upper() for j,p in enumerate(parts)},
         words={'part%d'%(j+1):p for j,p in enumerate(parts)})
json.dump(out,open('../results/part1_solution.json','w'),indent=1)
print(ct); print(key*6); print(pt, round(out['quadgram_mean'],3))
