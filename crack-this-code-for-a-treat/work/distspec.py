import math,random,statistics as st
BF='/Users/doranchak/projects/github/colossus/ngram_data/english/english_bigrams.txt'
b={};tot=0
for l in open(BF):
    k,v=l.split();b[k]=int(v);tot+=int(v)
lp={k:math.log10(v/tot) for k,v in b.items()}
FL=math.log10(0.5/tot)
mono={}
for k,v in b.items():
    mono[k[0]]=mono.get(k[0],0)+v
mt=sum(mono.values())
def pmi(a,c):
    return lp.get(a+c,FL)-math.log10(mono[a]/mt)-math.log10(mono.get(c,1)/mt)
L2="EECDRTEACOTOACSUNNAUTTRLOOSEUSXFCNSYHTEEYTCTAO";L3="TVAOMNUSEHTPEENHEETSSWTRUNGEGHIWEDLETOOISOAOCL"
import sys
for name,t in [('L2',L2),('L3',L3),('L23',L2+L3)]:
    n=len(t);rows=[]
    for d in range(1,n):
        v=[pmi(t[i],t[i+d]) for i in range(n-d)]
        rows.append((st.mean(v),d,len(v)))
    rows.sort(reverse=True)
    print(name,' '.join(f'd{d}:{m:.2f}' for m,d,c in rows[:10] if c>=8))
