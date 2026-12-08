import pickle,collections,random,itertools,numpy as np
seq=pickle.load(open('work/seq.pkl','rb'))
full=[it['t'] for it in seq]
c=collections.Counter(full)
T=[t for t,v in c.items() if v>=15]
def alt(s,a,b):
    r=[x for x in s if x==a or x==b]
    return sum(1 for i in range(len(r)-1) if r[i]!=r[i+1]), len(r)
def maxalt(na,nb): 
    m=min(na,nb); return 2*m-(1 if na==nb else 0)
res=[]
rng=random.Random(1)
# null: expected transitions for random order = 2*na*nb/(na+nb)
for a,b in itertools.combinations(T,2):
    k,n=alt(full,a,b); na,nb=c[a],c[b]
    e=2*na*nb/(na+nb); var=2*na*nb*(2*na*nb-na-nb)/((na+nb)**2*(na+nb-1))
    z=(k-e)/var**.5
    res.append((z,a,b,k,maxalt(na,nb),na,nb))
res.sort(reverse=True)
zs=np.array([r[0] for r in res])
print('pairs',len(res),'mean z %.2f'%zs.mean(),'sd %.2f'%zs.std())
print('top:')
for r in res[:25]: print('z=%.2f %s-%s trans %d/max %d (n=%d,%d)'%r)
SM={46,3,38,0,11,16,29,41,64,69,9,13}
zsm=[r[0] for r in res if r[1] in SM and r[2] in SM]
zbb=[r[0] for r in res if r[1] not in SM and r[2] not in SM]
zmix=[r[0] for r in res if (r[1] in SM)!=(r[2] in SM)]
print('small-small mean z %.2f (n=%d)'%(np.mean(zsm),len(zsm)))
print('big-big mean z %.2f (n=%d)'%(np.mean(zbb),len(zbb)))
print('mixed mean z %.2f (n=%d)'%(np.mean(zmix),len(zmix)))
