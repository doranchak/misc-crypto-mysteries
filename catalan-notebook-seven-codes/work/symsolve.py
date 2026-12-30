import pickle,math,random,sys,json
lang=sys.argv[1]; seq=json.loads(sys.argv[2]); spaces=sys.argv[3]=='1' if len(sys.argv)>3 else False
S=pickle.load(open(f'{lang}_stats.pkl','rb'))
q=S['q'];tot=S['tot'];wc=S['wc']
floor=math.log10(0.01/tot)
Q={k:math.log10(v/tot) for k,v in q.items()}
wt=sum(wc.values())
A='ABCDEFGHIJKLMNOPQRSTUVWXYZ'
def score(p):
    if spaces:
        t=' '+p+' '
        s=sum(Q.get(t[i:i+4],floor) for i in range(len(t)-3))
        for w in p.split():
            s+= (math.log10(wc[w]/wt)+2) if w in wc else -4
        return s
    else:
        return sum(Q.get(p[i:i+4],floor) for i in range(len(p)-3))
syms=sorted(set(x for x in seq if x!='_'))
best=[]
random.seed(1)
for r in range(200):
    pool=list(A);random.shuffle(pool)
    key={s:pool[i] for i,s in enumerate(syms)}
    dec=lambda k:''.join(' ' if x=='_' else k[x] for x in seq)
    cur=score(dec(key));T=2
    for it in range(6000):
        k2=dict(key);a=random.choice(syms)
        if random.random()<0.5:
            b=random.choice(syms);k2[a],k2[b]=k2[b],k2[a]
        else:
            n=random.choice(A)
            for b in syms:
                if k2[b]==n:k2[b]=k2[a]
            k2[a]=n
        s=score(dec(k2))
        if s>cur or random.random()<math.exp((s-cur)/T): key,cur=k2,s
        T=max(0.03,T*0.9993)
    best.append((round(cur,1),dec(key)))
best=sorted(set(best),reverse=True)
for b in best[:10]: print(b)
