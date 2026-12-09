#!/opt/homebrew/bin/python3.11
import sys
from collections import defaultdict
key=dict(x.split('=') for x in sys.argv[1].split())
ms=defaultdict(list)
for i,line in enumerate(open('vocab100k.txt')):
    w,p=line.split(); w=w.upper()
    if w.isalpha(): ms[''.join(sorted(w))].append(w)
for ln in open('transcription_2012.txt').read().split('\n'):
    if not ln.strip(): continue
    out=[]
    for w in ln.split():
        dec=''.join(key.get(c,'?') for c in w)
        k=''.join(sorted(dec)); c=ms.get(k,[])
        out.append(f"{w}:{dec}->{'/'.join(c[:3]) if c else '['+k.lower()+']'}")
    print('  '.join(out))
