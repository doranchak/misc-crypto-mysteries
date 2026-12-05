import sys, json, bisect
sys.path.insert(0,'work')
from load import load
D={}
for line in open('work/codebook.txt'):
    line=line.split('#')[0].strip()
    if not line: continue
    g,w=line.split(None,1); D[g]=w.strip()
msgs=load()
for i,m in enumerate(msgs,1):
    print(f'== {m["hdr"]}')
    out=[]
    for g in m['g']:
        out.append(D.get(g, '['+g+']'))
    print(' '.join(out)); print()
# alphabetical check
ks=sorted(D)
bad=[(a,D[a],b,D[b]) for a,b in zip(ks,ks[1:]) if D[a].upper().replace('-','')>D[b].upper().replace('-','')]
print('ORDER VIOLATIONS:',bad)
