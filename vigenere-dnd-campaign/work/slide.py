import sys; sys.path.insert(0,'.')
from common import *
W=int(sys.argv[1]) if len(sys.argv)>1 else 14
words=set()
for f in ['/usr/share/dict/web2','/usr/share/dict/propernames']:
    for w in open(f):
        w=w.strip().upper()
        if w.isalpha() and 3<=len(w)<=13: words.add(w)
extra='LUFFY ZORO NAMI USOPP SANJI CHOPPER ROBIN FRANKY BROOK JINBE STRAWHAT ONEPIECE GRANDLINE TREASURE TREASURES SUNNY MERRY'.split()
words|=set(extra)
words=sorted(words)
print('scores of known:',qs(toidx('IWILLSHOWYOUWO')),qs(toidx('LETUSBEGINNOWX')))
by={}
for w in words: by.setdefault(len(w),[]).append(w)
n=len(A); best=[]
for m,ws in by.items():
    K=np.array([[ord(ch)-65 for ch in w] for w in ws])
    KT=K[:,np.arange(W)%m]
    for s in range(n-W+1):
        P=(A[s:s+W][None,:]-KT)%26
        k=((P[:,:-3]*26+P[:,1:-2])*26+P[:,2:-1])*26+P[:,3:]
        sc=Q[k].mean(1)
        top=np.argsort(-sc)[:3]
        for t in top: best.append((float(sc[t]),s,ws[t]))
best.sort(reverse=True)
import pickle; pickle.dump(best,open('slide_best.pkl','wb'))
seen=set()
for sc,s,w in best[:80]:
    print(round(sc,3),s,w,dec(CT[s:s+W+6],w))
