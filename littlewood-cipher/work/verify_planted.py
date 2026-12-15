import random, numpy as np
def letters(s): return ''.join(c for c in s.upper() if c.isalpha())
L=379
R=np.arange(10000,100000+600,dtype=np.float64)
EN=np.floor((np.log10(R)-np.floor(np.log10(R)))*1e7+0.5).astype(np.int64); SH=(EN%100)%26
FREQ=np.array([8.17,1.49,2.78,4.25,12.70,2.23,2.02,6.09,6.97,0.15,0.77,4.03,2.41,6.75,7.51,1.93,0.10,5.99,6.33,9.06,2.76,0.98,2.36,0.15,1.97,0.07]); LP=np.log(FREQ/FREQ.sum())
def brute(ct):
    c=np.array([ord(x)-65 for x in ct]); sc=np.empty(90000)
    for b in range(0,90000,10000):
        idx=np.arange(b,b+10000)[:,None]+np.arange(len(c))[None,:]
        sc[b:b+10000]=LP[(c[None,:]-SH[idx])%26].sum(axis=1)
    z=(sc-sc.mean())/sc.std(); o=np.argsort(-z)[:3]; return [(int(10000+i),round(float(z[i]),1)) for i in o]
wp=letters(open('/private/tmp/claude-501/s/698599058578/scratchpad/lw/dl/wp.txt',encoding='utf-8',errors='ignore').read()[200000:400000])
random.seed(7)
for t in range(5):
    Np=random.randint(10000,99999-L); off=random.randint(0,len(wp)-L); P=wp[off:off+L]
    C=''.join(chr((ord(a)-65+int(k))%26+65) for a,k in zip(P,SH[Np-10000:Np-10000+L]))
    print(Np, brute(C))
