"""Final transcription: units.pkl + manual fixes -> ordered tokens, nulls, key, alignment.
Reading order (decipherment order): pages 14->1, columns right->left, rows bottom->top, left glyph first."""
import pickle,json,collections,re,numpy as np
from PIL import Image
units=pickle.load(open('work/units.pkl','rb'))
ccs,ccreps=pickle.load(open('work/ccs_cl.pkl','rb'))
G4=pickle.load(open('work/groups4.pkl','rb'))['groups']
GT=pickle.load(open('work/gtypes4.pkl','rb'))
item_by_xy={(it['page'],it['x0'],it['y0']):it for it in GT['items']}
cnt=collections.Counter(u['t'] for u in units)
SMALL={45,3,37,0,9,11,16,29,40,63,68,13}
MAZE={56,129,104,64,106,55,116,54,110,114}
FX=json.load(open('work/manual_fixes.json'))
# ---- CC-level splits of tall merged units
def cc_of_unit(u):
    out=[]
    for (x0,y0) in u['parts']:
        it=item_by_xy[(u['page'],x0,y0)]; out+=G4[it['gid']]
    return out
def mask_of(ccl):
    y0=min(ccs[i]['y0'] for i in ccl);y1=max(ccs[i]['y1'] for i in ccl);x0=min(ccs[i]['x0'] for i in ccl);x1=max(ccs[i]['x1'] for i in ccl)
    m=np.zeros((y1-y0,x1-x0),bool)
    for i in ccl:
        d=ccs[i];h,w=d['shape'];bm=np.unpackbits(d['bm'])[:h*w].reshape(h,w).astype(bool)
        m[d['y0']-y0:d['y1']-y0,d['x0']-x0:d['x1']-x0]|=bm
    return m,(x0,y0,x1,y1)
P=6
def match(m):
    h,w=m.shape;a=int(m.sum());best=None
    for ri,(rh,rw,ra,rm) in enumerate(GT['reps']):
        if abs(rh-h)>5 or abs(rw-w)>5 or abs(ra-a)>0.12*max(a,ra): continue
        H=max(h,rh)+2*P;W=max(w,rw)+2*P;A=np.zeros((H,W),bool);A[P:P+h,P:P+w]=m;bx=1e9
        for dy in range(-3,4):
            for dx in range(-3,4):
                B=np.zeros((H,W),bool);B[P+dy:P+dy+rh,P+dx:P+dx+rw]=rm;bx=min(bx,np.count_nonzero(A^B))
        r=bx/max(a,ra)
        if r<0.12 and (best is None or r<best[1]): best=(ri,r)
    return best
def split_ccs(ccl,axis):
    k0,k1=('y0','y1') if axis==0 else ('x0','x1')
    L=sorted(ccl,key=lambda i:ccs[i][k0]);parts=[[L[0]]];mx=ccs[L[0]][k1]
    for i in L[1:]:
        if ccs[i][k0]>mx+4: parts.append([i])
        else: parts[-1].append(i)
        mx=max(mx,ccs[i][k1])
    return parts
def decompose(ccl,depth=0):
    m,_=mask_of(ccl); b=match(m)
    if b is not None and cnt.get(b[0],0)>=2: return [(ccl,b[0])]
    for ax in (0,1):
        parts=split_ccs(ccl,ax)
        if len(parts)>1 and depth<4:
            out=[]
            for p in parts: out+=decompose(p,depth+1)
            return out
    return [(ccl,None)]
newid=2000
splitkeys={tuple(x) for x in FX.get('split',[])}
out=[]
for u in units:
    if (u['page'],u['x0'],u['y0']) in splitkeys:
        pieces=decompose(cc_of_unit(u))
        matched=[(c,t) for c,t in pieces if t is not None and t<1000]
        rest=[i for c,t in pieces if t is None for i in c]
        if rest: matched.append((rest,None))
        for ccl,t in matched:
            _,(x0,y0,x1,y1)=mask_of(ccl)
            if t is None:
                b=match(mask_of(ccl)[0])
                if b is not None: t=b[0]
                else: t=newid;newid+=1
            out.append(dict(page=u['page'],col=u['col'],x0=x0,y0=y0,x1=x1,y1=y1,t=t,parts=u['parts'],split=True,cc=list(ccl)))
    else:
        d=dict(u); d['cc']=cc_of_unit(u); out.append(d)
units=out
# ---- manual merges (by unit top-left)
for grp in FX.get('merge_units',[]):
    sel=[u for u in units if [u['page'],u['x0'],u['y0']] in grp]
    assert len(sel)==len(grp),grp
    keep=max(sel,key=lambda u:cnt.get(u['t'],0) if u['t']<1000 else -1)
    if FX.get('merge_keep_first',True) and len(grp)==2: keep=[u for u in sel if [u['page'],u['x0'],u['y0']]==grp[0]][0]
    keep=dict(keep); keep.update(x0=min(u['x0'] for u in sel),y0=min(u['y0'] for u in sel),x1=max(u['x1'] for u in sel),y1=max(u['y1'] for u in sel),merged=True,cc=[i for u in sel for i in u['cc']])
    t=FX.get('merge_type',{}).get(str(grp[0]))
    units=[u for u in units if u not in sel]+[keep]
# ---- regroup: listed CCs (page,x0,y0) become one unit each, taken from whatever unit held them
ccidx={(d['page'],d['x0'],d['y0']):i for i,d in enumerate(ccs)}
for grp in FX.get('regroup',[]):
    ids=[ccidx[tuple(x)] for x in grp]; idset=set(ids)
    for u in units: u['cc']=[i for i in u['cc'] if i not in idset]
    units=[u for u in units if u['cc']]
    for u in units:
        if u.get('regrouped'): continue
    m,(x0,y0,x1,y1)=mask_of(ids); b=match(m)
    t=b[0] if (b is not None and cnt.get(b[0],0)>=2) else newid
    if t==newid: newid+=1
    units.append(dict(page=grp[0][0],col=None,x0=x0,y0=y0,x1=x1,y1=y1,t=t,parts=[],cc=ids,regrouped=True))
# recompute bbox/col of units that lost CCs
for u in units:
    if u['cc']:
        _,(x0,y0,x1,y1)=mask_of(u['cc']); u.update(x0=x0,y0=y0,x1=x1,y1=y1)
    if u.get('col') is None: u['col']=min(range(8),key=lambda k:abs(59+297.5*k+97-(u['x0']+u['x1'])/2))+1
# ---- peel pin nulls (single CCs of a pin shape) out of composite letter units
pincl=collections.Counter()
for u in units:
    if u['t'] in SMALL and len(u['cc'])==1: pincl[(ccs[u['cc'][0]]['cl'],u['t'])]+=1
cl2pin={}
for (cl,t),n in pincl.items():
    if n>=3: cl2pin[cl]=t
peeled=0;extra=[]
for u in units:
    if u['t'] in SMALL or u['t'] in MAZE or len(u['cc'])<2: continue
    pins=[i for i in u['cc'] if ccs[i]['cl'] in cl2pin]
    rest=[i for i in u['cc'] if i not in pins]
    if pins and rest:
        for i in pins:
            d=ccs[i]; extra.append(dict(page=u['page'],col=u['col'],x0=d['x0'],y0=d['y0'],x1=d['x1'],y1=d['y1'],t=cl2pin[d['cl']],parts=[],cc=[i],peeled=True))
        m,(x0,y0,x1,y1)=mask_of(rest); u.update(x0=x0,y0=y0,x1=x1,y1=y1,cc=rest)
        b=match(m)
        if b is not None and cnt.get(b[0],0)>=2: u['t']=b[0]
        peeled+=len(pins)
units+=extra
print('peeled pins',peeled)
NULLT=SMALL|MAZE|set(FX.get('nulltypes',[]))
for u in units:
    if [u['page'],u['x0'],u['y0']] in FX.get('retype',[]): u['t']=newid; newid+=1
for u in units:
    if [u['page'],u['x0'],u['y0']] in FX.get('null_units',[]): u['null_override']=True
# ---- reading order: per column bottom-up greedy rows
order=[]
bycol=collections.defaultdict(list)
for u in units: bycol[(u['page'],u['col'])].append(u)
for (p,c) in sorted(bycol,key=lambda k:(-k[0],-k[1])):
    rem=sorted(bycol[(p,c)],key=lambda u:-u['y1']); r=0
    while rem:
        base=rem[0]['y1']
        row=[u for u in rem if base-u['y1']<=30]
        for u in sorted(row,key=lambda u:u['x0']): u['rrow']=r; order.append(u)
        rem=[u for u in rem if u not in row]; r+=1
for i,u in enumerate(order): u['ridx']=i; u['null']=(u['t'] in NULLT) or u.get('null_override',False)
pickle.dump(order,open('work/final_units.pkl','wb'))
print('units',len(order),'letters',sum(1 for u in order if not u['null']),'nulls',sum(1 for u in order if u['null']))
