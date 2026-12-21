import json, numpy as np, re
M=np.load('results/joint_M.npy'); K=json.load(open('results/joint_keys.json'))
L=open('results/ciphertext_AZ.txt').read()
paras=[p for p in L.split('\n') if p.strip()]
W=set(w.strip().upper() for w in open('/usr/share/dict/words') if len(w.strip())>1)|{'A','I'}
for k,nj in (('2',2),('3',1),('4',1)):
    words=paras[int(k)].split()
    junk=words[-nj:]
    print(k, junk)
    key=K[k]; p=len(key)
    for ph in range(p):
        out=[]
        j=ph
        for w in junk:
            s=''
            for c in w:
                if c.isalpha(): s+=chr(65+M[(ord(c)-65-key[j%p])%26]); j+=1
            out.append(s)
        good=sum(o in W for o in out)
        if good: print('  phase',ph,out)
