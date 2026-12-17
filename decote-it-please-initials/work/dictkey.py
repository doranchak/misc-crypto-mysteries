import sys
sys.path.insert(0,'.')
from common import *
parts=load_parts()
cts=[''.join(w[0] for w in p).upper() for p in parts]
cts.append(''.join(cts))
words=[l.split()[0] for l in open('count_1w_top50k.txt')][:50000]
extra=['revenge','vengeance','initials','initialsinone','enonislaitini','revengei','eridanus','grus','ursa','initial','one','venge','vigenere']
for p in parts: extra+= [w.lower() for w in p]
words=[w for w in dict.fromkeys(words+extra) if w.isalpha() and len(w)>=2]
for ci,ct in enumerate(cts):
    for rev in (False,True):
        c=ct[::-1] if rev else ct
        res=[]
        for mode in ('vig','beau','var'):
            for w in words:
                p=vdec(c,w,mode)
                res.append((qs(toidx(p)),mode,w))
        res.sort(reverse=True)
        print('part',ci+1,'rev' if rev else 'fwd', [(round(s,3),m,w) for s,m,w in res[:8]])
