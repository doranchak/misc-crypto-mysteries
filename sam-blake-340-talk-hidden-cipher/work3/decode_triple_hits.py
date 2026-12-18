import numpy as np
import sys
S=sys.argv[1]  # folder holding perms.bin and perms.txt written by work3/genperms.py
P=np.fromfile(S+'/perms.bin',dtype=np.uint16).reshape(-1,286).astype(int)
names=open(S+'/perms.txt').read().split('\n'); ix={n:i for i,n in enumerate(names)}
ct=open('src/hidden_text_page1.txt').read().replace('\n','')
for a,b,c in [('11x26 T0 diagr id r0 write','11x26 T0 spiral id r0 write','11x26 dec1,3 read'),('11x26 T0 diagr id r0 write','11x26 T0 spiral fh r0 write','11x26 dec1,23 read')]:
    A,B,C=P[ix[a]],P[ix[b]],P[ix[c]]
    comp=A[B[C]]; pt=''.join(ct[k] for k in comp)
    print(pt); i=pt.find('dnatechnology'); print(i, pt[i-30:i+45]); print('CT idx of crib', comp[i:i+13].tolist())
