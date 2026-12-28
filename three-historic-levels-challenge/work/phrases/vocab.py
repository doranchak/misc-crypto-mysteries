import sys, re, unicodedata, collections, math
cnt=collections.Counter()
for f in sys.argv[2:]:
    t=open(f,encoding='utf-8',errors='ignore').read()
    if 'Vulg' in f: t=re.sub(r'\[\d+:\d+\]|###.*','',t)
    t=unicodedata.normalize('NFKD',t.lower()); t=''.join(c for c in t if not unicodedata.combining(c)).replace('æ','ae').replace('œ','oe')
    ws=re.findall(r'[a-z]+',t)
    w = 20 if 'phrases' in f else 1
    for x in ws: cnt[x]+=w
cnt={w:c for w,c in cnt.items() if c>=2 or len(w)<=12}
tot=sum(cnt.values())
with open(sys.argv[1],'w') as o:
    for w,c in sorted(cnt.items(),key=lambda x:-x[1]):
        if len(w)==1 and w not in ('a','e','o'): continue
        o.write('%s %.3f\n'%(w,math.log(c/tot)))
print(len(cnt),'words')
