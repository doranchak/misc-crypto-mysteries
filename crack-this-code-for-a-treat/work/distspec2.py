import math,random,statistics as st,sys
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
def spec(t):
    n=len(t);rows=[]
    for d in range(1,n-8):
        f=st.mean(pmi(t[i],t[i+d]) for i in range(n-d))
        r=st.mean(pmi(t[i+d],t[i]) for i in range(n-d))
        rows.append((f,d,'f'));rows.append((r,d,'r'))
    rows.sort(reverse=True);return rows
plant=open('/private/tmp/claude-501/s/386591563603/scratchpad/t34/plant.txt').read().strip()
pt="CONGRATULATIONSYOUHAVECRACKEDTHECODESENDMEAPRIVATEMESSAGEWITHTHEWORDBELOWTOCLAIMYOURTREATNOW"[:92]
print('plain', [(round(m,2),d,x) for m,d,x in spec(pt)[:4]])
print('plant', [(round(m,2),d,x) for m,d,x in spec(plant)[:4]])
L2="EECDRTEACOTOACSUNNAUTTRLOOSEUSXFCNSYHTEEYTCTAO";L3="TVAOMNUSEHTPEENHEETSSWTRUNGEGHIWEDLETOOISOAOCL"
for nm,t in [('L2',L2),('L3',L3),('L23',L2+L3)]:
    print(nm, [(round(m,2),d,x) for m,d,x in spec(t)[:6]])
