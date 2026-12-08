import pickle,collections,random,math
seq=pickle.load(open('work/seq.pkl','rb'))
SMALL={46,3,38,0,11,16,29,41,64,69,9,13}
big=[it['t'] for it in seq if it['t'] not in SMALL]
print('big tokens',len(big),'types',len(set(big)))
def gaps(s,maxg=12):
    last={};g=collections.Counter()
    for i,x in enumerate(s):
        if x in last: g[i-last[x]]+=1
        last[x]=i
    return [g[k] for k in range(1,maxg+1)]
print('big gaps ',gaps(big))
R=[0]*12
for t in range(200):
    s=big[:];random.shuffle(s)
    for k,v in enumerate(gaps(s)): R[k]+=v/200
print('shuffled',[round(x,1) for x in R])
# repeated ngrams
def rep(s,n):
    c=collections.Counter(tuple(s[i:i+n]) for i in range(len(s)-n+1))
    return sum(v-1 for v in c.values() if v>1), c.most_common(5)
for n in (2,3,4):
    r,top=rep(big,n)
    rr=0
    for t in range(50):
        s=big[:];random.shuffle(s);rr+=rep(s,n)[0]/50
    print(n,'repeats',r,'shuffled',round(rr,1),top)
# full sequence incl small
full=[it['t'] for it in seq]
for n in (2,3,4,5):
    r,top=rep(full,n); rr=0
    for t in range(50):
        s=full[:];random.shuffle(s);rr+=rep(s,n)[0]/50
    print('full',n,r,round(rr,1),top[:3])
