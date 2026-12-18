import sys,re
from collections import Counter
CT=''.join(open('/private/tmp/claude-501/s/845569979731/scratchpad/work/ct.txt').read().split()).upper()
tc=Counter(CT); n=len(CT)
for path in sys.argv[1:]:
    s=re.sub('[^A-Z]','',open(path,encoding='utf-8',errors='replace').read().upper())
    if len(s)<n: continue
    c=Counter(s[:n]); best=(10**9,0)
    def dist(c): return sum(abs(c[k]-tc[k]) for k in set(c)|set(tc))
    d=dist(c)
    for i in range(len(s)-n):
        if d<best[0]: best=(d,i)
        a,b=s[i],s[i+n]
        # update distance incrementally
        d-=abs(c[a]-tc[a]); c[a]-=1; d+=abs(c[a]-tc[a])
        d-=abs(c[b]-tc[b]); c[b]+=1; d+=abs(c[b]-tc[b])
    print(path.split('/')[-1],'best L1 dist',best[0],'at',best[1],s[best[1]:best[1]+80])
