import numpy as np, itertools
s=open('ct.txt').read().strip()
A='ABCDEFGHIJKLMNOPQRSTUVWXYZ'
E=np.array([8.167,1.492,2.782,4.253,12.702,2.228,2.015,6.094,6.966,0.153,0.772,4.025,2.406,6.749,7.507,1.929,0.095,5.987,6.327,9.056,2.758,0.978,2.360,0.150,1.974,0.074])/100
lE=np.log(E)
t=np.array([A.index(c) for c in s if c!='?']); n=len(t)
P=int(__import__('sys').argv[1]); pen=float(__import__('sys').argv[2])
# For each phase j and key value k, emission matrix em[j-col uses key[j]].
res=[]
for key in itertools.product(range(26),repeat=P):
    key=np.array(key)
    # em[pos, state] where state = key index used
    em=lE[(t[:,None]-key[None,:])%26]   # n x P
    # Viterbi: state s at pos i -> normally s+1 at i+1; slip: any other state with penalty
    V=em[0].copy()
    for i in range(1,n):
        nxt=np.roll(V,1)  # from s-1 to s
        alt=V.max()-pen
        V=np.maximum(nxt,alt)+em[i]
    res.append((V.max(),key))
res.sort(key=lambda x:-x[0])
for sc,k in res[:10]: print(round(sc/n,3),''.join(A[x] for x in k))
