import numpy as np
Q=np.load('work/quad_en.npy')
L=open('results/ciphertext_AZ.txt').read()
paras=[p for p in L.split('\n') if p.strip()]
c=np.array([ord(x)-65 for x in paras[1] if x.isalpha()])
first=c[:28]
words=set(w.strip().upper() for w in open('/usr/share/dict/words') if w.strip().isalpha() and 3<=len(w.strip())<=14)
def sc(a): return Q[a[:-3]*17576+a[1:-2]*676+a[2:-1]*26+a[3:]].sum()
res=[]
for w in words:
    k=np.array([ord(x)-65 for x in w])
    for ph in range(len(w)):
        ks=k[(np.arange(28)+ph)%len(k)]
        for sign in (-1,1):
            p=(first+sign*ks)%26
            res.append((sc(p),w,ph,sign,''.join(chr(65+x) for x in p)))
res.sort(reverse=True)
for r in res[:15]: print(round(float(r[0]),1),r[1:4])
open('results/line1_dict_top.txt','w').write('\n'.join(f'{r[0]:.1f} {r[1]} {r[2]} {r[3]} {r[4]}' for r in res[:200]))
