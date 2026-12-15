import sys, random, collections
sys.path.insert(0,'.')
from gen import encipher
from detect import cyc_score
M=57
pts=[l.strip() for l in open('controls_pt.txt')]
random.seed(3)
for n,pt in enumerate(pts[:6]):
    h1,k,start=encipher(pt,M)
    p=7; key=[random.randrange(M) for _ in range(p)]
    vig=[(h+key[i%p])%M for i,h in enumerate(h1)]
    diff=[h1[0]]+[(h1[i]-h1[i-1])%M for i in range(1,len(h1))]
    cs=[];s=0
    for v in diff: s=(s+v)%M; cs.append(s)
    rnd=h1[:]; random.shuffle(rnd)
    cnt=collections.Counter(h1)
    print(n, 'uniq',len(cnt), 'H1',cyc_score(h1,M),'H1+5',cyc_score([(x+5)%M for x in h1],M),'vig7',cyc_score(vig,M),'shuffled',cyc_score(rnd,M),'diff',cyc_score(diff,M),'cumsum(diff)+3',cyc_score([(x+3)%M for x in cs],M))
    if n==0:
        open('ctl0_h1.num','w').write(' '.join(map(str,h1)))
        open('ctl0_pt.txt','w').write(pt)
print('challenge', cyc_score([int(x) for x in open('cipher.num').read().split()],M))
