"""Themed keywords (the names in the story) and u/pretz's IC figure."""
import sys,os; H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H)
import numpy as np, json
from pages import *; from stats import ic
T=np.fromfile(sys.argv[1]+"/en26.bin",np.uint8); W5=26**np.arange(4,-1,-1)
sc=lambda p: round(float(T[sum(p[i:len(p)-4+i]*W5[i] for i in range(5))].mean()),1)
K="STERNWOOD SALTER GEIGER MARLOWE CARMEN VIVIAN BRODY REGAN TEXT RUTLEDGE".split()
sal="".join(letters(x) for x in SALTER_TEXT); page="".join(block(i) for i in range(7))
def decs(c,k):
    n=len(c);k=np.array([ord(x)-65 for x in k]);kk=np.resize(k,n);p=np.zeros(n,int);q=np.zeros(n,int)
    for i in range(n): p[i]=(c[i]-(k[i] if i<len(k) else p[i-len(k)]))%26; q[i]=(c[i]-(k[i] if i<len(k) else c[i-len(k)]))%26
    return dict(vigenere=(c-kk)%26,beaufort=(kk-c)%26,variant=(c+kk)%26,autokey_plain=p,autokey_cipher=q)
out={}
for n,t in (("Sternwood page",page),("Sternwood block 1",block(0)),("Salter message",sal)):
    c=np.array([ord(x)-65 for x in t]); r=sorted(((sc(p),k,m) for k in K for m,p in decs(c,k).items()),reverse=True)[:3]; cz=max((sc((c-s)%26),s) for s in range(26)); out[n]=dict(best=r,best_caesar=cz); print(n,r,"caesar",cz)
b="".join(block(i) for i in (0,1,2)); print("IC blocks 1-3 =",round(ic(b),4),len(b)); out["IC blocks 1-3"]=round(ic(b),4)
json.dump(out,open(H+"/../results/themed.json","w"),indent=1)
