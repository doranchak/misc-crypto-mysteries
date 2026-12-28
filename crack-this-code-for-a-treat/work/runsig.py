import random
exec(open('work/runs.py').read().split('runs=[]')[0])
# fraction of random pairs good
tot=0;g=0
for a in t:
    for b in t:
        tot+=1;g+= (a+b) in good
p=g/tot;print('p(good)=',round(p,3))
# simulate max run over all offsets for shuffled texts
def maxrun(s):
    best=0
    for d in range(1,n):
        for sign in (1,-1):
            cur=0
            for i in range(n-d):
                bgm=(s[i]+s[i+d]) if sign==1 else (s[i+d]+s[i])
                if bgm in good: cur+=1; best=max(best,cur)
                else: cur=0
    return best
random.seed(1)
ms=[]
for k in range(300):
    l=list(t);random.shuffle(l);ms.append(maxrun(''.join(l)))
ms.sort()
print('null max-run distribution: median',ms[150],'95%',ms[285],'99%',ms[297],'max',ms[-1], 'frac>=24',sum(m>=24 for m in ms)/300)
