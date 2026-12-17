# "Snake" pixel orders (boustrophedon rows/cols, zigzag diagonals, spiral) for LSB extraction.
# Usage: python3.11 snake_lsb.py image.png [--control]
import sys, numpy as np
from PIL import Image
im=np.array(Image.open(sys.argv[1]).convert('RGB')).astype(np.uint8)
control='--control' in sys.argv
H,W,_=im.shape
def order_snake_rows(H,W):
    idx=np.arange(H*W).reshape(H,W).copy(); idx[1::2]=idx[1::2,::-1]; return idx.ravel()
def order_snake_cols(H,W):
    idx=np.arange(H*W).reshape(H,W).T.copy(); idx[1::2]=idx[1::2,::-1]; return idx.ravel()
def order_zigzag(H,W):
    out=[]
    for s in range(H+W-1):
        ys=np.arange(max(0,s-W+1),min(H,s+1)); xs=s-ys
        if s%2==0: ys,xs=ys[::-1],xs[::-1]
        out.append(ys*W+xs)
    return np.concatenate(out)
def order_spiral(H,W,inward=True):
    idx=np.arange(H*W).reshape(H,W); out=[]
    t,b,l,r=0,H-1,0,W-1
    while t<=b and l<=r:
        out.append(idx[t,l:r+1]); t+=1
        if t<=b: out.append(idx[t:b+1,r]); r-=1
        if t<=b and l<=r: out.append(idx[b,l:r+1][::-1]); b-=1
        if l<=r and t<=b: out.append(idx[t:b+1,l][::-1]); l+=1
    o=np.concatenate(out); return o if inward else o[::-1]
orders={'snake_rows':order_snake_rows(H,W),'snake_rows_up':order_snake_rows(H,W)[::-1],
        'snake_cols':order_snake_cols(H,W),'zigzag':order_zigzag(H,W),
        'spiral_in':order_spiral(H,W,True),'spiral_out':order_spiral(H,W,False)}
flat=im.reshape(-1,3).copy()
if control:  # plant a payload in snake_rows order, RGB bit0 msb, to prove the scan finds it
    msg=np.frombuffer(b'COCOON control payload PK\x03\x04',np.uint8)
    bits=np.unpackbits(msg); o=orders['snake_rows']; n=len(bits)//3+1
    sub=flat[o[:n]].reshape(-1); sub[:len(bits)]=(sub[:len(bits)]&0xFE)|bits; flat[o[:n]]=sub.reshape(-1,3)
KEYS=[b'COCOON',b'cocoon',b'E381',b'e381',b'SNAKE',b'snake',b'LOTUS',b'lotus',b'BUTTERFLY',b'http',b'PK\x03\x04',b'\x89PNG',b'\xff\xd8\xff',b'Salted__',b'GIF8',b'%PDF',b'7z\xbc\xaf',b'Rar!']
hits=0; best=[]
for oname,o in orders.items():
    px=flat[o]
    for plane in (0,1):
        for cname,sel in (('R',[0]),('G',[1]),('B',[2]),('RGB',[0,1,2]),('BGR',[2,1,0])):
            bits=((px[:,sel]>>plane)&1).ravel()
            for pack in ('msb','lsb'):
                b=bits[:len(bits)//8*8].reshape(-1,8)
                if pack=='lsb': b=b[:,::-1]
                by=np.packbits(b,axis=1).ravel(); raw=by.tobytes()
                head=by[:2000]; pr=np.mean(((head>=32)&(head<127))|(head==10)|(head==13))
                found=[(k,raw.find(k)) for k in KEYS if 0<=raw.find(k)<(64 if len(k)<5 else len(raw))]
                if found: hits+=1; print('HIT',oname,plane,cname,pack,found)
                best.append((pr,oname,plane,cname,pack,raw[:48]))
best.sort(reverse=True)
for r in best[:6]: print('top printable %.3f %s bit%d %s %s %r'%r)
print('layouts',len(best),'hits',hits)
