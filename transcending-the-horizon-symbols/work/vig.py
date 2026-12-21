import collections, sys
L = open('results/ciphertext_AZ.txt').read()
paras = [p for p in L.split('\n') if p.strip()]
EN = [8.17,1.49,2.78,4.25,12.70,2.23,2.02,6.09,6.97,0.15,0.77,4.03,2.41,6.75,7.51,1.93,0.10,5.99,6.33,9.06,2.76,0.98,2.36,0.15,1.97,0.07]
import math
LOG=[math.log(x/100) for x in EN]
def solve(s, p):
    key=[]
    for i in range(p):
        col=s[i::p]
        best=max(range(26), key=lambda k: sum(LOG[(ord(c)-65-k)%26] for c in col))
        key.append(best)
    return key
def dec(par, key, p):
    out=[];j=0
    for c in par:
        if c.isalpha():
            out.append(chr(65+(ord(c)-65-key[j%p])%26)); j+=1
        else: out.append(c)
    return ''.join(out)
for k,p in [(2,11),(3,13),(4,16)]:
    s=[c for c in paras[k] if c.isalpha()]
    key=solve(s,p)
    print(k,p,''.join(chr(65+x) for x in key), key)
    print(dec(paras[k],key,p)[:200])
