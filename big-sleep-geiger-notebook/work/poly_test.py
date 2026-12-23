"""Vigenere / Beaufort (free key, periods 2-10), dictionary keywords for Vigenere, Beaufort,
variant Beaufort and both autokeys, Caesar shifts, and table-as-key readings."""
import sys,os,random,json,re; H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H)
import numpy as np
from pages import *
from masc_test import run,ctrl,S,letters as L
random.seed(5); rng=np.random.default_rng(5)
sal="".join(L(x) for x in SALTER_TEXT); b1=block(0); page="".join(block(i) for i in range(7))
tg={"salter+stern1":sal+b1,"sternwood page":page,"salter":sal}
res={}
def sh(s): l=list(s);random.shuffle(l);return "".join(l)
print("free-key polyalphabetic (score per 5-gram; controls = English with a random key)")
for k,t in tg.items():
    for per in range(2,11):
        for m in ("vig","bea"):
            lines=[("real",t)]+[(f"n{i}",sh(t)) for i in range(16)]
            tr={}
            if m=="vig":
                for i in range(8):
                    p=L(ctrl(len(t))[1])[:len(t)]; key=rng.integers(0,26,per)
                    lines.append((f"c{i}","".join(chr((ord(c)-65+key[j%per])%26+65) for j,c in enumerate(p)))); tr[f"c{i}"]=p
            o=run(lines,"en26.bin",26,f"{m}{per}",R=8,I=8000); nul=[v[0] for i,v in o.items() if i[0]=="n"]
            r=dict(text=k,mode=m,period=per,real=o["real"][0],null_mean=round(np.mean(nul),1),null_max=max(nul))
            if tr: r["ctrl_mean"]=round(np.mean([o[i][0] for i in tr]),1); r["ctrl_solved"]=sum(np.mean([a==b for a,b in zip(o[i][1],p)])>.8 for i,p in tr.items())
            res[f"{k}|{m}{per}"]=r
            if r["real"]>r["null_max"] or m=="vig": print(r,flush=True)
# dictionary keys
T=np.fromfile(S+"/en26.bin",np.uint8); W5=26**np.arange(4,-1,-1)
def score(P): return T[sum(P[:,i:P.shape[1]-4+i]*W5[i] for i in range(5))].mean(1)
words=sorted({w.strip().upper() for w in open("/usr/share/dict/words") if 3<=len(w.strip())<=14 and w.strip().isalpha()}|set("STERNWOOD SALTER GEIGER MARLOWE PHILIPMARLOWE VIVIAN CARMEN BRODY REGAN MARS EDDIEMARS LUNDGREN AGNES CHANDLER RAYMONDCHANDLER BIGSLEEP THEBIGSLEEP HAWKS BOGART BACALL FAULKNER BRACKETT FURTHMAN WARNER RUTLEDGE NORRIS OHLS CANINO HOLLYWOOD LAVERNETERRACE ARTHURGWYNNGEIGER".split()))
def decs(c,key):
    n=len(c);k=np.array([ord(x)-65 for x in key]);kk=np.resize(k,n)
    a=[(c-kk)%26,(kk-c)%26,(c+kk)%26]
    p=np.zeros(n,int);q=np.zeros(n,int)
    for i in range(n):
        p[i]=(c[i]-(k[i] if i<len(k) else p[i-len(k)]))%26
        q[i]=(c[i]-(k[i] if i<len(k) else c[i-len(k)]))%26
    return a+[p,q]
NM=["vigenere","beaufort","variant","autokey-plain","autokey-cipher"]
print("dictionary keys:",len(words))
for k,t in tg.items():
    def best(t):
        c=np.array([ord(x)-65 for x in t]); B=(-1,)
        for i in range(0,len(words),4000):
            ch=words[i:i+4000]; D=np.array([decs(c,w) for w in ch]); s=score(D.reshape(-1,len(c))); j=int(s.argmax())
            if s[j]>B[0]: B=(round(float(s[j]),1),ch[j//5],NM[j%5])
        return B
    r=best(t); nul=[best(sh(t))[0] for _ in range(4)]; c=[ctrl(len(t))[1] for _ in range(5)]
    e=[round(float(score(np.array([[ord(x)-65 for x in L(p)[:len(t)]]]))[0]),1) for p in c]
    res["dict|"+k]=dict(best=r,null_best=nul,english_plain=e); print(k,res["dict|"+k],flush=True)
# themed keys on their own
json.dump(res,open(H+"/../results/poly_test.json","w"),indent=1,default=str)
