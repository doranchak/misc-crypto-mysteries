import numpy as np
L=open('results/ciphertext_AZ.txt').read()
paras=[p for p in L.split('\n') if p.strip()]
for i,p in enumerate(paras): print(i, len([c for c in p if c.isalpha()]), p[:90])
def vig(t,key,sign=-1,off=0):
    out=[];j=0
    for c in t:
        if c.isalpha():
            out.append(chr(65+(ord(c)-65+sign*(ord(key[j%len(key)])-65+off))%26)); j+=1
        else: out.append(c)
    return ''.join(out)
for key in ['VIGENERE','TRANSCENDINGTHEHORIZON','HORIZON','SYMBOLSANDDIGITS','ALTCODES','ALT']:
  for off in (0,1):
    for s in (-1,1):
      print(key,off,s,vig(paras[1],key,s,off))
print('----')
c=[x for x in paras[1] if x.isalpha()]
rk=[x for x in paras[0] if x.isalpha()]
for st in range(0,20):
    print(st, ''.join(chr(65+(ord(a)-ord(b))%26) for a,b in zip(c,rk[st:])))
