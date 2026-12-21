import json, re
L=open('results/ciphertext_AZ.txt').read()
paras=[p for p in L.split('\n') if p.strip()]
K=json.load(open('results/joint_keys.json'))
keys={k:''.join(chr(65+(x+23)%26) for x in K[k]) for k in K}
# find key strings in other paragraphs
for k,ks in keys.items():
    for i,p in enumerate(paras):
        if ks in p: print('key of para',k,ks,'found in para',i,'word index',p.split().index(next(w for w in p.split() if ks in w)))
def plainvig(text,key):
    out=[];j=0
    for c in text:
        if c.isalpha(): out.append(chr(65+(ord(c)-ord(key[j%len(key)]))%26)); j+=1
        else: out.append(c)
    return ''.join(out)
for k,nj in (('2',2),('3',1),('4',1)):
    p=paras[int(k)]
    d=plainvig(p,keys[k])
    print(k, d.split()[-nj-1:])
