# Search exact self-translations of the hex colour map (anon00f tiles his messages)
import json
cells=json.load(open('results/cells.json'))
col={(c['r'],c['h']):c['c'] for c in cells}
res=[]
for dr in range(0,23):
    for dh in range(-40,41):
        if (dr+dh)%2 or (dr==0 and dh<=0): continue
        same=tot=0
        for (r,h),c in col.items():
            q=(r+dr,h+dh)
            if q in col:
                tot+=1; same+=col[q]==c
        if tot>=20: res.append((same/tot,tot,dr,dh))
res.sort(reverse=True)
for x in res[:15]: print(x)
