import sys,numpy as np,math,itertools
sys.path.insert(0,'.')
from qg import score,A
s=open('ct.txt').read().strip()
t=np.array([A.index(c) for c in s.replace('?','')])
E=np.log(np.array([8.167,1.492,2.782,4.253,12.702,2.228,2.015,6.094,6.966,0.153,0.772,4.025,2.406,6.749,7.507,1.929,0.095,5.987,6.327,9.056,2.758,0.978,2.360,0.150,1.974,0.074])/100)
for off in [1,0]:
  for P in [1,3,6]:
    tt=t[off:]; L=len(tt)//2*2; tt=tt[:L]
    C1=tt[0::2]; C2=tt[1::2]; m=len(C1); col=np.arange(m)%P
    rows=[]
    for u in range(26):
        for v in range(26):
            if math.gcd(math.gcd(u,v),26)!=1: continue
            x=(u*C1+v*C2)%26
            tot=0; ks=[]
            for j in range(P):
                xc=x[col==j]
                sc=[E[(xc+k)%26].sum() for k in range(26)]
                k=int(np.argmax(sc)); tot+=sc[k]; ks.append(k)
            rows.append((tot/m,u,v,ks))
    rows.sort(reverse=True)
    print('off',off,'P',P,[(round(r[0],3),r[1],r[2]) for r in rows[:6]])
    # combine top rows
    best=None
    for r1,r2 in itertools.permutations(rows[:12],2):
        det=(r1[1]*r2[2]-r1[2]*r2[1])%26
        if math.gcd(det,26)!=1: continue
        p1=(r1[1]*C1+r1[2]*C2+np.array(r1[3])[col])%26
        p2=(r2[1]*C1+r2[2]*C2+np.array(r2[3])[col])%26
        pt=np.empty(2*m,int); pt[0::2]=p1; pt[1::2]=p2
        sc=score(pt)/(2*m-3)
        if best is None or sc>best[0]: best=(sc,r1[:3],r2[:3],''.join(A[x] for x in pt))
    print('   best combo',round(best[0],3),best[1],best[2],best[3][:90])
