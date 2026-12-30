import sys, json, numpy as np
from PIL import Image
jpgdir, medjson, outdir = sys.argv[1:4]
_cache={}
def oriented(n):
    if n in _cache: return _cache[n]
    im=Image.open(f'{jpgdir}/{n}.jpg').convert('RGB')
    if int(n)%2==1: im=im.rotate(180)
    a=np.asarray(im).astype(int); bright=a.mean(-1); sat=a.max(-1)-a.min(-1)
    ink=(bright<150)|((sat>70)&(bright<210))
    sub=ink[100:-100,300:-300]; ys,xs=np.nonzero(sub); r=np.nonzero(sub.sum(1)>10)[0]
    y0=r[0]; x0,x1=np.percentile(xs,[0.2,99.8]).astype(int)
    ox,oy=max(0,x0+300-40),max(0,y0+100-40); s=min(1.0,1700/(x1+300+40-ox))
    _cache[n]=(im,ox,oy,s); return _cache[n]
def crop(n,box,H=120,pad=6):
    im,ox,oy,s=oriented(n); fx0,fy0,fx1,fy1=box
    c=im.crop((ox+int((fx0-pad)/s),oy+int((fy0-pad)/s),ox+int((fx1+pad)/s),oy+int((fy1+pad)/s)))
    return c.resize((max(1,round(c.width*H/c.height)),H),Image.LANCZOS)
M=json.load(open(medjson))
manifest={}
common=['a','b','c','d','e','f','g','i','l','m','n','o','p','q','r','s','t','u','v','&']
for k in common:
    name='et' if k=='&' else k
    for j,e in enumerate(M[k][:3]):
        fn=f"{name}{'' if j==0 else '_'+str(j+1)}.jpg"
        crop(e['scan'],e['box']).save(f'{outdir}/{fn}',quality=88)
        manifest.setdefault(name,[]).append(dict(file=fn,page=e['page'],line=e['line']))
manual=[('h','0017',(767,898,805,940),'p03',12),('j','0035',(1155,135,1205,205),'p20',1),
 ('x','0019',(928,688,979,719),'p05',9),('y','0053',(772,808,832,856),'p38',7),
 ('z','0053',(757,926,801,956),'p38',8),('z2','0058',(695,525,765,610),'p43',6),
 ('G2','0033',(707,233,775,278),'p18',2),('pour','0017',(856,778,906,828),'p03',10),
 ('i2','0017',(464,400,491,447),'p03',5),('v2','0044',(646,580,678,640),'p29',7),
 ('dapos','0045',(612,180,650,250),'p30',2)]
for name,scan,box,pg,ln in manual:
    fn=f'{name}.jpg'; crop(scan,box).save(f'{outdir}/{fn}',quality=88)
    manifest.setdefault(name,[]).append(dict(file=fn,page=pg,line=ln))
json.dump(manifest,open(f'{outdir}/glyphs.json','w'),indent=1)
print(len(manifest),'glyph classes')
