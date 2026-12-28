"""Exhaustive Hill 2x2 (affine) attack on even-aligned pairs; also A=1 numbering. Prints scores only."""
import numpy as np, itertools, math
ct=open('results/ciphertext.txt').read().strip()
Q=np.full(26**4,-12.0)
tot=0; rows=[]
for l in open('/Users/doranchak/projects/github/colossus/ngram_data/english/english_quadgrams.txt'):
    g,c=l.split(); rows.append((g,int(c))); tot+=int(c)
for g,c in rows:
    i=((ord(g[0])-65)*26+ord(g[1])-65)*26*26+(ord(g[2])-65)*26+ord(g[3])-65
    Q[i]=math.log10(c/tot)
mono=np.log10(np.array([8.2,1.5,2.8,4.3,12.7,2.2,2.0,6.1,7.0,0.15,0.77,4.0,2.4,6.7,7.5,1.9,0.095,6.0,6.3,9.1,2.8,0.98,2.4,0.15,2.0,0.074])/100)
EF=10**mono/ (10**mono).sum()
def qscore(p):
    idx=((p[:-3]*26+p[1:-2])*26+p[2:-1])*26+p[3:]
    return Q[idx].mean()
res=[]
for off in (0,1):
    c=np.array([(ord(ch)-65+off)%26 for ch in ct[:174]])
    x=c[0::2]; y=c[1::2]
    cand=[]
    for a in range(26):
        for b in range(26):
            for e in range(26):
                if (a%2==0 and b%2==0) or (a%13==0 and b%13==0): continue
                p=(a*x+b*y+e)%26
                cnt=np.bincount(p,minlength=26); exp=EF*len(p)
                cand.append((-((cnt-exp)**2/exp).sum(),a,b,e))
    cand.sort(reverse=True); top=cand[:150]
    for (s1,a,b,e),(s2,cc,d,f) in itertools.product(top,top):
        if (a*d-b*cc)%2==0 or (a*d-b*cc)%13==0: continue
        p1=(a*x+b*y+e)%26; p2=(cc*x+d*y+f)%26
        p=np.empty(174,dtype=int); p[0::2]=p1; p[1::2]=p2
        p=(p-off)%26
        res.append((qscore(p),off,(a,b,e,cc,d,f),''.join(chr(65+v) for v in p)))
res.sort(reverse=True)
for r in res[:5]: print('%.3f off=%d key=%s'%(r[0],r[1],r[2]))
open('results/hill2_top.txt','w').write('\n'.join('%.3f %d %s %s'%r for r in res[:50]))
# reference: english mean quadgram logprob
import re
t=open('/private/tmp/claude-501/s/386591563603/scratchpad/corp/pg1342.txt',encoding='utf-8',errors='ignore').read(); t=re.sub('[^A-Z]','',t.upper())[50000:50174]
print('english ref %.3f'%qscore(np.array([ord(ch)-65 for ch in t])))
