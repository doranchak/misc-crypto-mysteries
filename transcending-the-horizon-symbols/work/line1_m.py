import numpy as np
Q=np.load('work/quad_en.npy')
M=np.load('results/joint_M.npy')
x='BGZW OGXXHM QPKZAQYZPYU HO GZWYK'
def sc(s):
    a=np.array([ord(c)-65 for c in s if c.isalpha()]); return Q[a[:-3]*17576+a[1:-2]*676+a[2:-1]*26+a[3:]].mean()
Minv=np.argsort(M)
for c in range(26):
    a=''.join(chr(65+M[(ord(ch)-65+c)%26]) if ch.isalpha() else ch for ch in x)
    b=''.join(chr(65+(Minv[ord(ch)-65]+c)%26) if ch.isalpha() else ch for ch in x)
    print(c, round(float(sc(a)),2), a, round(float(sc(b)),2), b)
