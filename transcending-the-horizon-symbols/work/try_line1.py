import numpy as np
M=np.load('results/joint_M.npy')
Minv={M[i]:i for i in range(26)}
L=open('results/ciphertext_AZ.txt').read()
paras=[p for p in L.split('\n') if p.strip()]
def dec(t,key,mode,off,ph=0):
    out=[];j=ph
    for c in t:
        if c.isalpha():
            x=ord(c)-65; k=ord(key[j%len(key)])-65
            if mode=='straight': y=(x-k-off)%26
            elif mode=='Mstraightkey': y=M[(x-k-off)%26]
            elif mode=='Mkey': y=M[(x-Minv[k]-off)%26]
            out.append(chr(65+y)); j+=1
        else: out.append(c)
    return ''.join(out)
for mode in ('straight','Mstraightkey','Mkey'):
    for off in range(26):
        s=dec(paras[1],'VIGENERE',mode,off)
        if 'THINK' in s or off==0: print(mode,off,s)
