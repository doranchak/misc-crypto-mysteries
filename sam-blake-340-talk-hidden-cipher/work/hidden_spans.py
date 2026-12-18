import pymupdf, numpy as np, sys
d=pymupdf.open(sys.argv[1])
zoom=2
for i,p in enumerate(d):
    pix=p.get_pixmap(matrix=pymupdf.Matrix(zoom,zoom),alpha=False)
    img=np.frombuffer(pix.samples,dtype=np.uint8).reshape(pix.height,pix.width,pix.n)[:,:,:3].astype(int)
    for b in p.get_text('dict')['blocks']:
        for l in b.get('lines',[]):
            for s in l['spans']:
                t=s['text'].strip()
                if not t: continue
                x0,y0,x1,y1=[int(v*zoom) for v in s['bbox']]
                x0=max(x0,0);y0=max(y0,0);x1=min(x1,pix.width);y1=min(y1,pix.height)
                if x1<=x0 or y1<=y0:
                    print('p',i+1,'OFFPAGE',s['bbox'],t[:60]); continue
                reg=img[y0:y1,x0:x1].reshape(-1,3)
                med=np.median(reg,axis=0)
                c=s['color']; col=np.array([(c>>16)&255,(c>>8)&255,c&255])
                contrast=np.abs(col-med).sum()
                # also check spread in region: if all pixels ~ equal => nothing visible
                spread=np.abs(reg-med).sum(axis=1).max()
                if contrast<60 or spread<40:
                    print('p',i+1,'contrast',int(contrast),'spread',int(spread),hex(c),round(s['size'],1),t[:80])
