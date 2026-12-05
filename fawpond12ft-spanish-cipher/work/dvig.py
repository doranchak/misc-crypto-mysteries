import sys;sys.path.insert(0,'.')
import lm, numpy as np, random, math
ct=''.join(c for c in open('ct.txt').read() if c.isalpha())
C=np.array([ord(c)-65 for c in ct]); n=len(C); I=np.arange(n)
def solve(a,b,C,restarts=5):
    best=-1e9
    for r in range(restarts):
        k=[random.randrange(26) for _ in range(a+b)]
        def dec(k):
            K=(np.array(k[:a])[I%a]+np.array(k[a:])[I%b])%26
            return (C-K)%26
        s=lm.score_arr(dec(k));imp=True
        while imp:
            imp=False
            for i in range(a+b):
                for v in range(26):
                    if v==k[i]:continue
                    k2=k[:];k2[i]=v;s2=lm.score_arr(dec(k2))
                    if s2>s:s,k,imp=s2,k2,True
        best=max(best,s)
    return best/(n-3)
random.seed(7)
# control
q=open('dl/quijote.txt',encoding='utf-8').read();T=lm.norm(q[300000:301000])[:n]
P=np.array([ord(c)-65 for c in T]);K=(np.array([3,17,4,9,22,1,8])[I%7]+np.array([5,12,19,0,7,14,2,11,25,6,13])[I%11])%26
print('control 7x11', round(solve(7,11,(P+K)%26,8),3))
res=[]
for a in range(2,16):
    for b in range(a+1,16):
        if math.lcm(a,b)<=40: continue
        res.append((round(solve(a,b,C,3),3),a,b))
res.sort(reverse=True);print(res[:6])
