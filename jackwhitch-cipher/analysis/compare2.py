import json, sys
from ids import SEQ
from stroke_fit import NAMES
from collections import defaultdict
fit = json.load(open(sys.argv[1]))
glyphs=[]
for r in range(1,9):
    if str(r) not in fit: continue
    for g in fit[str(r)]:
        glyphs.append((r, ''.join('1' if n in g['on'] else '0' for n in NAMES)))
print(len(glyphs))
byid=defaultdict(list)
for i,(r,p) in enumerate(glyphs):
    byid[SEQ[i]].append((i+1,p))
nok=0; ntot=0
for k,v in sorted(byid.items(), key=lambda kv:int(kv[0])):
    if len(v)>1:
        pats=set(p for _,p in v); ntot+=1
        if len(pats)==1: nok+=1
        print(k, 'OK  ' if len(pats)==1 else 'DIFF', [(i,p) for i,p in v])
print('classes agreeing',nok,'/',ntot,' distinct patterns',len(set(p for _,p in glyphs)))
