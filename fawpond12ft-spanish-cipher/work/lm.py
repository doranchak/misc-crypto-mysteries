import unicodedata, math, collections, pickle, os
def norm(s):
    s=unicodedata.normalize('NFD',s.upper())
    return ''.join(c for c in s if 'A'<=c<='Z')
def build():
    q=open('dl/quijote.txt',encoding='utf-8').read()
    a=q.find('*** START'); b=q.find('*** END')
    q=q[a:b]
    e=open('/Users/doranchak/projects/github/misc-crypto-mysteries/vcu-sidewalk-note/work/es_corpus.txt',encoding='utf-8').read()
    t=norm(q+e)
    c=collections.Counter(t[i:i+4] for i in range(len(t)-3))
    tot=sum(c.values())
    floor=math.log10(0.01/tot)
    tab={k:math.log10(v/tot) for k,v in c.items()}
    pickle.dump((tab,floor),open('quad.pkl','wb'))
    print(len(t),len(tab))
if not os.path.exists('quad.pkl'): build()
tab,floor=pickle.load(open('quad.pkl','rb'))
import numpy as np
Q=np.full(26**4,floor,dtype=np.float32)
for k,v in tab.items():
    Q[((ord(k[0])-65)*26+ord(k[1])-65)*26*26+(ord(k[2])-65)*26+ord(k[3])-65]=v
def score_arr(a):
    a=np.asarray(a)
    idx=((a[:-3]*26+a[1:-2])*26+a[2:-1])*26+a[3:]
    return float(Q[idx].sum())
def score(s):
    return score_arr([ord(c)-65 for c in s])
