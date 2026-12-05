import sys;sys.path.insert(0,'.')
import lm, numpy as np, random
lm.Q=np.load('/Users/doranchak/projects/github/misc-crypto-mysteries/vigenere-dnd-campaign/work/quad_en.npy')
exec(open('vig.py').read().split("random.seed(1)")[0])
random.seed(1);res=[]
for mode in ['vig','beau','var']:
    for p in range(1,26):
        s,k=solve(p,mode,4); res.append((round(s/(n-3),3),mode,p))
res.sort(reverse=True);print('periodic EN top',res[:4])
exec(open('autokey.py').read().split("random.seed(2)")[0])
res=[]
for mode in ['pvig','pbeau','pvar']:
    for L in range(1,16):
        s,k=solve(L,mode,4); res.append((round(s/(n-3),3),mode,L))
res.sort(reverse=True);print('autokey EN top',res[:4])
