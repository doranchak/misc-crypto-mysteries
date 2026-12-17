# keys from ALL archived John Watson blog entries: words, 2-6 word phrases (periodic) + running key at every offset; scores+keys only
import sys,re,html,glob; sys.path.insert(0,'.')
from common import *
import numpy as np
W=[]; texts=[]
for f in sorted(glob.glob('../src/watson-blog/*.html')):
    t=open(f,encoding='utf-8',errors='replace').read()
    t=re.sub(r'(?s)<script.*?</script>|<style.*?</style>','',t); t=html.unescape(re.sub(r'<[^>]+>',' ',t))
    ws=[w.upper() for w in re.findall(r'[A-Za-z]+',t)]; W.append(ws); texts.append(''.join(ws))
keys=set()
for ws in W:
    for n in range(1,7):
        for i in range(len(ws)-n+1): keys.add(''.join(ws[i:i+n]))
keys=[k for k in keys if 3<=len(k)<=40]
print(len(keys),'phrase keys')
parts=load_parts(); P=[''.join(w[0] for w in p).upper() for p in parts]
for pi in (1,2):
    c=toidx(P[pi]); n=len(c); res=[]
    for k0 in keys:
        k=np.resize(toidx(k0),n)
        for m,p in (('vig',(c-k)%26),('beau',(k-c)%26),('var',(c+k)%26)):
            idx=((p[:-3]*26+p[1:-2])*26+p[2:-1])*26+p[3:]; res.append((float(Q[idx].mean()),m,k0[:30]))
    full=''.join(texts); F=toidx(full)
    for o in range(0,len(F)-n):
        k=F[o:o+n]
        for m,p in (('vig',(c-k)%26),('beau',(k-c)%26),('var',(c+k)%26)):
            idx=((p[:-3]*26+p[1:-2])*26+p[2:-1])*26+p[3:]; res.append((float(Q[idx].mean()),m,'RUN@%d'%o))
    res.sort(reverse=True); print(pi+1,[(round(s,3),m,k) for s,m,k in res[:6]],flush=True)
