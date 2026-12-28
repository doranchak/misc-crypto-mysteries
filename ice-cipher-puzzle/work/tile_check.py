import json,collections,sys
B64='ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/'
tag,y_first,period,thr=sys.argv[1],float(sys.argv[2]),int(sys.argv[3]),30
G=json.load(open(f'results/glyphs_{tag}.json'))
rowsY=sorted(set(round(g['y']) for g in G)); dy=(rowsY[-1]-rowsY[0])/(len(rowsY)-1)
cells=collections.defaultdict(list); out=[]
for y in rowsY:
    r=sorted([g for g in G if round(g['y'])==y],key=lambda g:g['x'])
    ri=round((y-y_first)/dy)
    for k,g in enumerate(r):
        tr=ri%period if period==9 else ri%2
        tc=(k-1)%period
        bits=''.join('?' if v is None else ('1' if v>thr else '0') for v in g['vals'])
        g2=dict(x=round(g['x'],1),y=round(g['y'],1),layer=g['layer'],bits=bits,tr=tr,tc=tc,vals=[None if v is None else round(v,1) for v in g['vals']],alpha=[None if a is None else round(a,2) for a in g['alpha']])
        out.append(g2)
        if '?' not in bits: cells[(tr,tc)].append(bits)
tile={}
for key,v in sorted(cells.items()):
    c=collections.Counter(v); best=c.most_common(1)[0][0]; tile[key]=best
    if len(c)>1: print('disagree',key,dict(c))
print('cells with full copies',len(cells),'copies',sum(len(v) for v in cells.values()))
json.dump(dict(glyphs=out,tile={f'{a},{b}':t for (a,b),t in tile.items()}),open(f'results/tile_{tag}.json','w'))
R=max(a for a,b in tile)+1; C=max(b for a,b in tile)+1
for a in range(R): print(''.join(B64[int(tile[(a,b)],2)] if (a,b) in tile else '.' for b in range(C)))
