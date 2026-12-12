import sys;sys.path.insert(0,'.')
from common import *
import numpy as np, itertools
# monogram log probs from quadgram marginals approximation: use english freq
EF=np.array([8.17,1.29,2.78,4.25,12.7,2.23,2.02,6.09,6.97,0.15,0.77,4.03,2.41,6.75,7.51,1.93,0.1,5.99,6.33,9.06,2.76,0.98,2.36,0.15,1.97,0.07])/100
LF=np.log10(EF)
def run(c,alph=A):
    ci=np.array([alph.index(x) for x in c]); n=len(ci)//2*2
    X=ci[:n].reshape(-1,2).T  # 2 x m
    # rows: p_row = a*x0 + b*x1; score each row vector (a,b) independently by monogram fit at even/odd positions
    ab=np.array(list(itertools.product(range(26),repeat=2)))  # 676x2
    R=(ab@X)%26  # 676 x m
    sc=LF[R].sum(1)
    top=np.argsort(-sc)[:150]
    best=[]
    for i in top:
        for j in top:
            M=np.array([ab[i],ab[j]])
            det=int(round(np.linalg.det(M)))%26
            if np.gcd(det,26)!=1: continue
            P=(M@X)%26
            p=''.join(A[v] for v in P.T.reshape(-1))
            best.append((qs(p),tuple(ab[i]),tuple(ab[j]),p))
    best.sort(reverse=True)
    return best[:3]
if __name__=='__main__':
    for i in [3,4,5,7,8,9,10]:
        for off in (0,1):
            c=ct(i)[off:]
            for alph,nm in ((A,'A'),(KA,'KA')):
                b=run(c,alph)
                if not b: print('none');continue
                print('PK%d off%d %s'%(i,off,nm),round(b[0][0],3),b[0][1],b[0][2],b[0][3][:50])
