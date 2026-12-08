import pickle,collections,json
D=pickle.load(open('work/gtypes4.pkl','rb'))
items=D['items']
COLX=[59,359,657,952,1250,1547,1845,2142]
for it in items:
    cx=(it['x0']+it['x1'])/2
    it['col']=min(range(8),key=lambda k:abs(COLX[k]+97-cx))+1
seq=[]
bycol=collections.defaultdict(list)
for it in items: bycol[(it['page'],it['col'])].append(it)
for key in sorted(bycol):
    L=sorted(bycol[key],key=lambda it:it['y0'])
    rows=[]
    for it in L:
        placed=False
        if rows:
            r=rows[-1]
            ry0=min(x['y0'] for x in r); ry1=max(x['y1'] for x in r)
            ov=min(ry1,it['y1'])-max(ry0,it['y0'])
            if ov>0.4*min(it['y1']-it['y0'],ry1-ry0): r.append(it);placed=True
        if not placed: rows.append([it])
    for ri,r in enumerate(rows):
        for it in sorted(r,key=lambda x:x['x0']):
            it['row']=ri; seq.append(it)
for i,it in enumerate(seq): it['idx']=i
SMALL={45,3,37,0,9,11,16,29,40,63,68,13}
print(len(seq))
sm=[it['t'] for it in seq if it['t'] in SMALL]
print(len(sm))
print(' '.join(map(str,sm[:200])))
pickle.dump(seq,open('work/seq.pkl','wb'))
