# keys = every substring (len 3..30) of the blog letters, and of the blog word-initials; periodic + running; scores+keys only
import sys,re,html; sys.path.insert(0,'.')
from common import *
import numpy as np
t=open('../src/watson-blog/29june.html',encoding='utf-8',errors='replace').read()
t=re.sub(r'(?s)<script.*?</script>|<style.*?</style>','',t); t=html.unescape(re.sub(r'<[^>]+>',' ',t))
W=re.findall(r'[A-Za-z]+',t)
letters=''.join(W).upper(); inits=''.join(w[0] for w in W).upper()
parts=load_parts(); P=[''.join(w[0] for w in p).upper() for p in parts]
for src_name,src in (('letters',letters),('initials',inits)):
  for pi in (1,2):
    c=toidx(P[pi]); n=len(c); res=[]
    for L in list(range(3,31))+[n]:
      for o in range(len(src)-L+1):
        k=np.resize(toidx(src[o:o+L]),n)
        for m,p in (('vig',(c-k)%26),('beau',(k-c)%26),('var',(c+k)%26)):
          res.append((qs(p),m,L,o))
    res.sort(reverse=True)
    print(src_name,pi+1,[(round(s,3),m,L,o,src[o:o+L][:20]) for s,m,L,o in res[:5]],flush=True)
