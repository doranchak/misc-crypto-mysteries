import sys; sys.path.insert(0,'.')
from common import *
starts=[int(x) for x in sys.argv[1].split(',')]
W=int(sys.argv[2]) if len(sys.argv)>2 else 20
words=set()
for f in ['/usr/share/dict/web2','/usr/share/dict/propernames']:
    for w in open(f):
        w=w.strip().upper()
        if w.isalpha() and 3<=len(w)<=13: words.add(w)
extra='LUFFY ZORO NAMI USOPP SANJI CHOPPER ROBIN FRANKY BROOK JINBE STRAWHAT ONEPIECE GRANDLINE TREASURES SUNNY MERRY GOLDROGER'.split()
words|=set(extra); words=sorted(words)
by={}
for w in words: by.setdefault(len(w),[]).append(w)
# Z/Q-aware scoring: treat Z,Q as neutral by replacing quadgrams containing them with a fixed decent score
for s in starts:
    best=[]
    for m,ws in by.items():
        K=np.array([[ord(ch)-65 for ch in w] for w in ws])
        KT=K[:,np.arange(W)%m]
        P=(A[s:s+W][None,:]-KT)%26
        k=((P[:,:-3]*26+P[:,1:-2])*26+P[:,2:-1])*26+P[:,3:]
        sc=Q[k].mean(1)
        for t in np.argsort(-sc)[:5]: best.append((float(sc[t]),ws[t]))
    best.sort(reverse=True)
    print('== start',s)
    for sc,w in best[:15]: print('  ',round(sc,3),w,dec(CT[s:s+W+10],w))
