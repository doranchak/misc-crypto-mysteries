import sys, collections, itertools, math
import numpy as np
c=[int(x) for x in open(sys.argv[1]).read().split()]
P=int(sys.argv[2]); M=int(sys.argv[3]) if len(sys.argv)>3 else 57; N=len(c)
cls=[[c[i] for i in range(N) if i%P==a] for a in range(P)]
cnt=np.zeros((P,M))
for a in range(P):
    for s in cls[a]: cnt[a,s]+=1
# row[a,b,d] = sum_s cnt[a,(s+d)] * cnt[b,s]  -> x(a) = y(b)+d
R=np.zeros((P,P,M))
for a in range(P):
    for b in range(P):
        for d in range(M):
            R[a,b,d]=np.dot(np.roll(cnt[a],-d),cnt[b])
for a in range(P):
    for b in range(a+1,P):
        row=R[a,b]; mu=row.mean(); sd=row.std()
        best=np.argsort(-row)[:3]
        print(a,b,[(int(d),int(row[d]),round((row[d]-mu)/sd,2)) for d in best])
# exhaustive for P<=6: key k (k0=0); x(a)=H1+k_a ; H2[a]-k_a = H2[b]-k_b -> x(a)=y(b)+(k_a-k_b)
if P<=6:
    pairs=[(a,b) for a in range(P) for b in range(a+1,P)]
    best=(-1,None)
    for k1 in range(M):
      for k2 in range(M):
        for k3 in range(M) if P>3 else [0]:
          base=np.zeros((M,M))
          kk=[0,k1,k2,k3]
          t0=0
          for (a,b) in pairs:
            if b<4 and b<P: t0+=R[a,b,(kk[a]-kk[b])%M]
          if P<=4:
            if t0>best[0]: best=(t0,(0,k1,k2,k3)[:P])
            continue
          # vectorize over k4 (and k5)
          k4=np.arange(M)[:,None]; k5=np.arange(M)[None,:]
          t=np.full((M,M),t0)
          for a in range(4):
            t=t+R[a,4][(kk[a]-k4)%M]
            if P>5: t=t+R[a,5][(kk[a]-k5)%M]
          if P>5: t=t+R[4,5][(k4-k5)%M]
          i=np.unravel_index(np.argmax(t),t.shape)
          if t[i]>best[0]: best=(t[i],(0,k1,k2,k3,int(i[0]),int(i[1]))[:P])
    print('best key',best)
