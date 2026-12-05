import sys; sys.path.insert(0,'.')
from common import *
W=int(sys.argv[1])
words=set()
for f in ['/usr/share/dict/web2','/usr/share/dict/propernames']:
    for w in open(f):
        w=w.strip().upper()
        if w.isalpha() and 3<=len(w)<=12: words.add(w)
words|=set('NAMI LUFFY ZORO USOPP SANJI CHOPPER ROBIN FRANKY BROOK JINBE STRAWHAT ONEPIECE TREASURES GOLDROGER MIKAN BELLMERE NOJIKO'.split())
words=sorted(words)
by={}
for w in words: by.setdefault(len(w),[]).append(w)
n=len(A); best=[]
for m,ws in by.items():
    K=np.array([[ord(ch)-65 for ch in w] for w in ws])
    KT=K[:,np.arange(W)%m]
    for s in range(n-W+1):
        P=(A[s:s+W][None,:]-KT)%26
        k=(((P[:,:-4]*26+P[:,1:-3])*26+P[:,2:-2])*26+P[:,3:-1])*26+P[:,4:]
        sc=F5[k].mean(1)
        for t in np.argsort(-sc)[:2]: best.append((float(sc[t]),s,ws[t]))
best.sort(reverse=True)
import pickle; pickle.dump(best,open(f'slide5_{W}.pkl','wb'))
for sc,s,w in best[:40]: print(round(sc,1),s,w)
