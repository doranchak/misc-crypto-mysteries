import pickle,math,random,sys
S=pickle.load(open('ca_stats.pkl','rb'))
q=S['q'];tot=S['tot'];wc=S['wc']
floor=math.log10(0.01/tot)
Q={k:math.log10(v/tot) for k,v in q.items()}
wtot=sum(wc.values())
def qs(t):
    t=' '+t+' '
    return sum(Q.get(t[i:i+4],floor) for i in range(len(t)-3))
A='ABCDEFGHIJKLMNOPQRSTUVWXYZ'
def solve(ct,iters=4000,restarts=60,wb=0.0):
    letters=sorted(set(c for c in ct if c.isalpha()))
    best=(-1e9,None)
    for r in range(restarts):
        key={c:random.choice(A) for c in letters}
        # start: distinct
        pool=list(A);random.shuffle(pool)
        key={c:pool[i] for i,c in enumerate(letters)}
        def dec(k): return ''.join(k.get(c,c) for c in ct)
        def sc(k):
            p=dec(k)
            s=qs(p)
            if wb:
                for w in p.split():
                    if '?' in w: continue
                    s+= wb*(math.log10(wc[w]/wtot)+3 if w in wc else -3)
            return s
        cur=sc(key);T=3.0
        for i in range(iters):
            k2=dict(key)
            c=random.choice(letters)
            if random.random()<0.5:
                # swap with another cipher letter's plain
                d=random.choice(letters); k2[c],k2[d]=k2[d],k2[c]
            else:
                new=random.choice(A)
                for d in letters:
                    if k2[d]==new: k2[d]=k2[c]
                k2[c]=new
            s=sc(k2)
            if s>cur or random.random()<math.exp((s-cur)/T):
                key,cur=k2,s
            T=max(0.05,T*0.999)
        if cur>best[0]: best=(cur,dec(key))
        yield cur,dec(key)
variants={
 'blot?':"JH ASZ JLKXNP F?XZG CVJKTAZ ULS W?J?NO KJZ I AOH?LDQ",
 'blotdel':"JH ASZ JLKXNP FXZG CVJKTAZ ULS WJNO KJZ I AOHLDQ",
 'blotdel_noX':"JH ASZ JLKNP FXZG CVJKTAZ ULS JNO KJZ I AOHLDQ",
}
random.seed(int(sys.argv[2]) if len(sys.argv)>2 else 1)
v=sys.argv[1]
res=sorted(set(solve(variants[v],wb=float(sys.argv[3]) if len(sys.argv)>3 else 0.0)),reverse=True)
for r in res[:12]: print('%.1f'%r[0],r[1])
