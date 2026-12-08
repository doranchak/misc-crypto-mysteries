# apply fragment merges -> units.pkl ; then align
import pickle,json,collections,re,numpy as np,sys
seq=pickle.load(open('work/seq.pkl','rb'))
SMALL={45,3,37,0,9,11,16,29,40,63,68,13}
MAZE={56,129,104,64,106,55,116,54,110,114}
A=pickle.load(open('work/align2.pkl','rb'))
key={int(k):v for k,v in json.load(open('work/key_align.json')).items()}
cnt=collections.Counter(it['t'] for it in seq)
ins={(t['page'],t['x0'],t['y0']) for t in [A['toks'][o[1]] for o in A['ops'] if o[0]=='I']}
idx={(it['page'],it['x0'],it['y0']):i for i,it in enumerate(seq)}
par=list(range(len(seq)))
def f(x):
    while par[x]!=x: par[x]=par[par[x]];x=par[x]
    return x
def gap(a,b):
    gx=max(0,max(a['x0'],b['x0'])-min(a['x1'],b['x1'])); gy=max(0,max(a['y0'],b['y0'])-min(a['y1'],b['y1']))
    return max(gx,gy)
manual=json.load(open('work/manual_fixes.json')) if len(sys.argv)>1 else {}
for k in ins:
    i=idx[k]; t=seq[i]
    if t['t'] in key and cnt[t['t']]>3: continue
    near=[(gap(it,t),j) for j,it in enumerate(seq) if j!=i and it['page']==t['page'] and it['col']==t['col'] and it['t'] not in SMALL|MAZE]
    near.sort()
    for d,j in near:
        if d<=3 or (d<=20 and d==near[0][0]): par[f(i)]=f(j)
for a,b in manual.get('merge',[]):
    par[f(idx[tuple(a)])]=f(idx[tuple(b)])
groups=collections.defaultdict(list)
for i in range(len(seq)): groups[f(i)].append(i)
units=[]; newid=1000
for g in groups.values():
    its=[seq[i] for i in g]
    keyed=[it['t'] for it in its if it['t'] in key]
    if len(its)==1: t=its[0]['t']
    elif keyed: t=max(keyed,key=lambda x:cnt[x])
    else: t=newid; newid+=1
    u=dict(page=its[0]['page'],col=its[0]['col'],x0=min(i['x0'] for i in its),x1=max(i['x1'] for i in its),y0=min(i['y0'] for i in its),y1=max(i['y1'] for i in its),t=t,parts=[(i['x0'],i['y0']) for i in its],row=its[0]['row'])
    units.append(u)
print('units',len(units))
pickle.dump(units,open('work/units.pkl','wb'))
