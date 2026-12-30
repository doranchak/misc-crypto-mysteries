# Segment full-page crops into lines and glyph boxes; align with transcription letters.
import sys, re, json, numpy as np
from PIL import Image
sys.path.insert(0, sys.argv[1])
from parse_tr import parse, letters
from scipy import ndimage
P = parse(sys.argv[2]); fulldir=sys.argv[3]; pages=sys.argv[4].split(',')
def mask(im):
    a=np.asarray(im.convert('RGB')).astype(int)
    hsv=np.asarray(im.convert('HSV')).astype(int)
    br=a.max(2); sat=hsv[...,1]
    return (br<150)|((sat>70)&(br<210))
def tokens(text):
    # symbols in the order written: letters (incl. ligature pour as one), '&'
    t=re.sub(r'~[^~]*~','',text); t=re.sub(r'\((?:k|r|g|y|b|grey|r/y)\)','',t)
    t=t.replace('[pour]','Φ').replace('[g?]','g').replace('ʰ⁼','h').replace('[?]','?')
    t=re.sub(r'\[(\w)\??\]',r'\1',t)
    import unicodedata
    out=[]
    for ch in t:
        d=unicodedata.normalize('NFD',ch)[0]
        if d.isalpha() or ch in '&Φ?': out.append(d.lower() if d!='Φ' else 'pour')
    return out
res={}
for pg in pages:
    p=[x for x in P if x['page']==pg][0]
    im=Image.open(f"{fulldir}/{p['scan']}.jpg"); m=mask(im)
    lab,n=ndimage.label(m, structure=np.ones((3,3)))
    objs=ndimage.find_objects(lab)
    comps=[]
    for i,sl in enumerate(objs):
        h=sl[0].stop-sl[0].start; w=sl[1].stop-sl[1].start
        area=(lab[sl]==i+1).sum()
        if area<25: continue
        comps.append(dict(y0=sl[0].start,y1=sl[0].stop,x0=sl[1].start,x1=sl[1].stop,area=int(area)))
    # line bands from row profile of big components' centers
    rows=np.zeros(m.shape[0])
    for c in comps:
        if c['area']>150: rows[c['y0']:c['y1']]+=1
    band=rows>0
    bands=[];y=0
    while y<len(band):
        if band[y]:
            s=y
            while y<len(band) and band[y]: y+=1
            bands.append([s,y])
        else: y+=1
    tl=[l for l in p['lines'] if l['text']]
    pass #,'text lines',len(tl), [b[1]-b[0] for b in bands])
    res[pg]=dict(bands=bands)

def glyph_groups(comps, b, H):
    y0,y1=b
    cs=[c for c in comps if y0<= (c['y0']+c['y1'])/2 <y1]
    cs.sort(key=lambda c:c['x0'])
    groups=[]
    for c in cs:
        if groups and c['x0'] <= groups[-1]['x1']+1:
            g=groups[-1]; g['x1']=max(g['x1'],c['x1']); g['y0']=min(g['y0'],c['y0']); g['y1']=max(g['y1'],c['y1']); g['area']+=c['area']; g['n']+=1
        else:
            groups.append(dict(c, n=1))
    bh=y1-y0
    keep=[g for g in groups if (g['y1']-g['y0'])>0.38*bh or g['area']>0.25*bh*bh]
    return keep
out={}
import os
for pg in pages:
    p=[x for x in P if x['page']==pg][0]
    im=Image.open(f"{fulldir}/{p['scan']}.jpg"); m=mask(im)
    lab,n=ndimage.label(m, structure=np.ones((3,3)))
    comps=[]
    for i,sl in enumerate(ndimage.find_objects(lab)):
        area=int((lab[sl]==i+1).sum())
        if area<25: continue
        comps.append(dict(y0=sl[0].start,y1=sl[0].stop,x0=sl[1].start,x1=sl[1].stop,area=area))
    rows=np.zeros(m.shape[0])
    for c in comps:
        if c['area']>150: rows[c['y0']:c['y1']]+=1
    bands=[];y=0
    while y<len(rows):
        if rows[y]>0:
            s=y
            while y<len(rows) and rows[y]>0: y+=1
            bands.append([s,y])
        else: y+=1
    tl=[tokens(l['text']) for l in p['lines'] if l['text']]
    tl=[t for t in tl if t]
    gl=[glyph_groups(comps,b,None) for b in bands]
    # order-preserving DP alignment of text lines to bands (bands may be skipped)
    L=len(tl); B=len(gl); INF=10**9
    D=[[INF]*(B+1) for _ in range(L+1)]; bk={}
    for j in range(B+1): D[0][j]=0
    for i in range(1,L+1):
        for j in range(1,B+1):
            a=D[i][j-1]; b=D[i-1][j-1]+abs(len(gl[j-1])-len(tl[i-1]))
            if b<=a: D[i][j]=b; bk[(i,j)]='m'
            else: D[i][j]=a; bk[(i,j)]='s'
    i,j=L,B; pairs=[]
    while i>0 and j>0:
        if bk[(i,j)]=='m': pairs.append((i-1,j-1)); i-=1; j-=1
        else: j-=1
    ok=0
    for i,j in pairs:
        if len(gl[j])!=len(tl[i]): continue
        ok+=1
        for t,g in zip(tl[i], gl[j]):
            out.setdefault(t,[]).append(dict(scan=p['scan'],page=pg,line=i+1,box=[g['x0'],g['y0'],g['x1'],g['y1']]))
    tl_n=len(tl)
    print(pg,'matched',ok,'of',len(tl))
json.dump(out, open(sys.argv[5],'w'))
print({k:len(v) for k,v in sorted(out.items())})
