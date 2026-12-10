import json,collections,math
d=json.load(open('cipher.json')); b=d['body']; N=len(b)
# iterate: model special col = phase 7 before t, phase 0 after t; estimate distributions from both halves, refine
def llr_from(spec_pos):
    sp=collections.Counter(b[i] for i in spec_pos); ot=collections.Counter(b[i] for i in range(N) if i not in spec_pos)
    ns=sum(sp.values()); no=sum(ot.values())
    return {s:math.log((sp[s]+0.5)/(ns+13))-math.log((ot[s]+0.5)/(no+13)) for s in set(b)}
t=700
for it in range(4):
    spec=set([i for i in range(t) if i%8==7]+[i for i in range(t,N) if i%8==0])
    llr=llr_from(spec)
    # score each t: sum llr over phase7 positions before t + phase0 after t
    best=None
    pre7=[0]*(N+1); post0=[0]*(N+1)
    for i in range(N): pre7[i+1]=pre7[i]+(llr[b[i]] if i%8==7 else 0)
    for i in range(N-1,-1,-1): post0[i]=post0[i+1]+(llr[b[i]] if i%8==0 else 0)
    sc=[(pre7[x]+post0[x],x) for x in range(N+1)]
    top=sorted(sc,reverse=True)[:8]; t=top[0][1]
    print('iter',it,'best t',t,[ (round(s,1),x) for s,x in top])
print('context around t:',b[t-30:t],'|',b[t:t+30])
# per-symbol llr table
for s,v in sorted(llr.items(),key=lambda x:-x[1]): print(s,round(v,2),end='  ')
print()
