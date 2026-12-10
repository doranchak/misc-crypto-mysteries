import json,collections,math
d=json.load(open('cipher.json')); b=d['body']; N=len(b)
cols=[b[i::8] for i in range(8)]
c7=collections.Counter(cols[7]); co=collections.Counter(''.join(cols[1:7]))
n7=len(cols[7]); no=sum(co.values())
llr={s:math.log((c7[s]+0.5)/(n7+13))-math.log((co[s]+0.5)/(no+13)) for s in set(b)}
# windowed best phase
W=160
for st in range(0,N-W+1,40):
    seg=range(st,st+W)
    sc=[sum(llr[b[i]] for i in seg if i%8==ph) for ph in range(8)]
    best=max(range(8),key=lambda p:sc[p])
    print(st,best,' '.join(f'{x:6.1f}' for x in sc))
