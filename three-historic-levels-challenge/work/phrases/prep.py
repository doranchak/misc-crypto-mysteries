import sys, re, unicodedata, numpy as np
out_l=[]; ws=[]; we=[]; pos=0
for f in sys.argv[2:]:
    t=open(f,encoding='utf-8',errors='ignore').read()
    if f.endswith('.txt') and 'Vulg' in f: t=re.sub(r'\[\d+:\d+\]|###.*','',t)
    t=unicodedata.normalize('NFKD',t.lower()); t=''.join(c for c in t if not unicodedata.combining(c))
    t=t.replace('æ','ae').replace('œ','oe')
    for w in re.findall(r'[a-z]+',t):
        ws.append(pos); out_l.append(w); pos+=len(w); we.append(pos)
s=''.join(out_l)
np.frombuffer(s.encode(),dtype=np.uint8).__sub__(97).astype(np.uint8).tofile(sys.argv[1]+'.let')
np.array(ws,dtype=np.int32).tofile(sys.argv[1]+'.ws'); np.array(we,dtype=np.int32).tofile(sys.argv[1]+'.we')
print(len(s),'letters',len(ws),'words')
