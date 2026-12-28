import math,statistics as st
BF='/Users/doranchak/projects/github/colossus/ngram_data/english/english_bigrams.txt'
b={};tot=0
for l in open(BF):
    k,v=l.split();b[k]=int(v);tot+=int(v)
lp={k:math.log10(v/tot) for k,v in b.items()}
FL=math.log10(0.5/tot)
mono={}
for k,v in b.items(): mono[k[0]]=mono.get(k[0],0)+v
mt=sum(mono.values())
def pmi(a,c): return lp.get(a+c,FL)-math.log10(mono[a]/mt)-math.log10(mono.get(c,1)/mt)
L2="EECDRTEACOTOACSUNNAUTTRLOOSEUSXFCNSYHTEEYTCTAO";L3="TVAOMNUSEHTPEENHEETSSWTRUNGEGHIWEDLETOOISOAOCL"
t=L2+L3;n=len(t);LW=15
res=[]
for s1 in range(n-LW+1):
    for s2 in range(n-LW+1):
        if abs(s1-s2)<LW: continue
        v=st.mean(pmi(t[s1+i],t[s2+i]) for i in range(LW))
        res.append((v,s1,s2))
res.sort(reverse=True)
for v,s1,s2 in res[:25]:
    print(round(v,3),s1,s2,t[s1:s1+LW],t[s2:s2+LW],' '.join(t[s1+i]+t[s2+i] for i in range(LW)))
