# try every word / 2-3 word phrase of the 29 June Watson blog entry as Vigenere/Beaufort keys for parts 2 and 3
import sys,re,html; sys.path.insert(0,'.')
from common import *
t=open('../src/watson-blog/29june.html',encoding='utf-8',errors='replace').read()
t=re.sub(r'(?s)<script.*?</script>|<style.*?</style>','',t); t=html.unescape(re.sub(r'<[^>]+>',' ',t))
W=[w.upper() for w in re.findall(r'[A-Za-z]+',t)]
keys=set(W)
for n in (2,3,4):
    for i in range(len(W)-n+1): keys.add(''.join(W[i:i+n]))
keys|={'BEARSKIN','BLOODYGUARDSMAN','THEBLOODYGUARDSMAN','BAINBRIDGE','JOHNWATSON','SHERLOCK','SHERLOCKHOLMES','WATSON','GUARDSMAN','AFGHANISTAN'}
parts=load_parts(); P=[''.join(w[0] for w in p).upper() for p in parts]
full=''.join(W)
for pi in (1,2):
  for rev in (0,1):
    c=P[pi][::-1] if rev else P[pi]
    res=[]
    for k in keys:
        for m in ('vig','beau','var'):
            res.append((qs(toidx(vdec(c,k,m))),m,k))
    # running key from blog text
    for off in range(len(full)-len(c)):
        for m in ('vig','beau','var'):
            res.append((qs(toidx(vdec(c,full[off:off+len(c)],m))),m,'RUN@%d'%off))
    res.sort(reverse=True)
    print(pi+1,'rev' if rev else 'fwd',[(round(s,3),m,k) for s,m,k in res[:6]])
