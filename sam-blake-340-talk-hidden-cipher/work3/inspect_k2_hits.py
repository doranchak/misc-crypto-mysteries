import numpy as np,sys
import sys
S=sys.argv[1]  # folder holding perms.bin and perms.txt written by work3/genperms.py
P=np.fromfile(S+'/perms.bin',dtype=np.uint16).reshape(-1,286).astype(int)
names=open(S+'/perms.txt').read().split('\n')
ct=open('src/hidden_text_page1.txt').read().replace('\n','')
for i,j in [(33,41),(35,392),(33,390),(809,545)]:
    comp=P[i][P[j]]; X=''.join(ct[k] for k in comp)
    print(names[i],'|',names[j]); 
    for r in range(11): print('  ',X[r*26:(r+1)*26])
    # find K2 placements
    crib='dnatechnology'
    pos={c:[k for k in range(286) if X[k]==c] for c in set(crib)}
    def dfs(j,path,a,b):
        if j==len(crib): print('   place',path,'steps',a,b, 'orig CT idx',[int(comp[p]) for p in path]); return
        for y in pos[crib[j]]:
            d=(y-path[-1])%286
            if d==a or d==b: dfs(j+1,path+[y],a,b)
            elif b is None and a is not None: dfs(j+1,path+[y],a,d)
    for x0 in pos['d']:
        for x1 in pos['n']:
            dfs(2,[x0,x1],(x1-x0)%286,None)
