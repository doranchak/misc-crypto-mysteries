from collections import Counter
L=["QDYGDUETYBKQIJDNQKVIEAUJOK","EECDRTEACOTOACSUNNAUTTRLOOSEUSXFCNSYHTEEYTCTAO","TVAOMNUSEHTPEENHEETSSWTRUNGEGHIWEDLETOOISOAOCL"]
def ic(s):
    c=Counter(s);n=len(s);return sum(v*(v-1) for v in c.values())/(n*(n-1))
for s in L+[L[1]+L[2], ''.join(L)]:
    c=Counter(s)
    print(len(s), round(ic(s),4), ''.join(f"{k}{v}" for k,v in sorted(c.items(),key=lambda x:-x[1])))
