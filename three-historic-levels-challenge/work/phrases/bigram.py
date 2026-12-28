import sys, re, unicodedata, collections, math
uni=collections.Counter(); bi=collections.Counter()
for f in ['dl/VulgClementine.txt','dl/Vulgate.txt','la_small.txt']:
    t=open(f,encoding='utf-8',errors='ignore').read()
    if 'Vulg' in f: t=re.sub(r'\[\d+:\d+\]|###.*','',t)
    t=unicodedata.normalize('NFKD',t.lower()); t=''.join(c for c in t if not unicodedata.combining(c)).replace('æ','ae').replace('œ','oe')
    for sent in re.split(r'[.;:!?\n]+',t):
        ws=['<s>']+re.findall(r'[a-z]+',sent)
        uni.update(ws); bi.update(zip(ws,ws[1:]))
N=sum(uni.values()); V=len(uni)
def lp(ws):
    s=0; prev='<s>'
    for w in ws:
        pu=(uni[w]+0.1)/(N+0.1*V)
        pb=(bi[(prev,w)]+ 5*pu)/(uni[prev]+5) if uni[prev] else pu
        s+=math.log(pb); prev=w
    return s
rows=[]
for line in open(sys.argv[1]):
    m=re.search(r'a=(.*)\| b=(.*)$',line)
    if not m: continue
    a=m.group(1).split(); b=m.group(2).split()
    rows.append((lp(a)+lp(b), line.split()[0], ' '.join(a), ' '.join(b), ' '.join(line.split()[1:5])))
rows.sort(reverse=True)
seen=set()
for r in rows:
    key=(r[2],r[3]) if r[2]<r[3] else (r[3],r[2])
    if key in seen: continue
    seen.add(key)
    print('%.1f %s %s | %s || %s'%(r[0],r[1],r[4],r[2],r[3]))
    if len(seen)>=25: break
