# Connected same-colour regions on the hex lattice
import json
cells=json.load(open('results/cells.json'))
col={(c['r'],c['h']):c['c'] for c in cells}
vis={(c['r'],c['h']):c['vis'] for c in cells}
D=[(0,2),(-1,1),(-1,-1),(0,-2),(1,-1),(1,1)]
seen={};regs=[]
for start in sorted(col):
    if start in seen: continue
    st=[start]; seen[start]=len(regs); reg=[start]
    while st:
        r,h=st.pop()
        for dr,dh in D:
            n=(r+dr,h+dh)
            if n in col and n not in seen and col[n]==col[start]:
                seen[n]=len(regs); st.append(n); reg.append(n)
    regs.append(reg)
print(len(regs))
for i,reg in enumerate(regs):
    full=sum(1 for c in reg if vis[c]>=0.99); part=len(reg)-full
    print(i,col[reg[0]],len(reg),'full',full,'partial',part,'first',min(reg))
