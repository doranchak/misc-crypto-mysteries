import sys, random
sys.path.insert(0,'.')
from gen import encipher
pts=[l.strip() for l in open('controls_pt.txt')]
random.seed(11)
for n in range(5):
    pt=pts[n+6]
    h1,k,start=encipher(pt,44)
    P=random.choice([5,6,7,8])
    key=[random.randrange(57) for _ in range(P)]
    h2=[(v+key[i%P])%57 for i,v in enumerate(h1)]
    open(f'planted{n}.num','w').write(' '.join(map(str,h2)))
    open(f'planted{n}_pt.txt','w').write(pt)
    print(n, 'P',P,'key',key)
