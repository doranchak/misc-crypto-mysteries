import pickle
for lang in ('ca','en'):
    wc=pickle.load(open(f'{lang}_stats.pkl','rb'))['wc']
    common={w:n for w,n in wc.items() if n>=3}
    # W2 pattern: c d e f g h a i i j  (10) ; also allow 9-letter variant where box-cluster is 2 glyphs
    res=[]
    for L in (9,10,11):
        for w,n in common.items():
            if len(w)!=L: continue
            # last three: i i j at positions L-3,L-2 equal ; position L-4 = a
            if w[L-3]!=w[L-2]: continue
            a=w[L-4]; h=w[L-5]
            others=w[:L-3]+w[L-1]
            if len(set(w[:L-3]))!=L-3: continue
            if w[L-3] in w[:L-3] or w[L-1] in w[:L-2]: continue
            w1=[x for x in common if len(x)==2 and x[0]==a and x[1] not in w]
            w3=[x for x in common if len(x)==5 and x[0]==a and x[4]==h and len(set(x))==5]
            if w1 and w3:
                res.append((n,w,sorted(w1,key=lambda x:-common[x])[:4],sorted(w3,key=lambda x:-common[x])[:6]))
    res.sort(reverse=True)
    print(lang,len(res))
    for r in res[:25]: print(r)
