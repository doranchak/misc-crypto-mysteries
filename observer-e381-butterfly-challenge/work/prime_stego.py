# Bits at prime-numbered pixel / byte positions of the post image.  Usage: python3 prime_stego.py image.png
import sys, numpy as np
from PIL import Image
im=np.array(Image.open(sys.argv[1]).convert('RGB'))
H,W,_=im.shape
def primes_upto(n):
    s=np.ones(n+1,bool); s[:2]=False
    for i in range(2,int(n**.5)+1):
        if s[i]: s[i*i::i]=False
    return np.nonzero(s)[0]
def report(tag,bits):
    for order in ('msb','lsb'):
        b=bits[:len(bits)//8*8].reshape(-1,8)
        if order=='lsb': b=b[:,::-1]
        by=np.packbits(b,axis=1).ravel()
        pr=np.mean((by>=32)&(by<127)|(by==10)|(by==13))
        head=by[:400]
        # longest printable run
        run=best=0
        for x in by[:20000]:
            run=run+1 if (32<=x<127) else 0; best=max(best,run)
        raw=by.tobytes()
        hits=[k for k in (b'COCOON',b'cocoon',b'E381',b'http',b'BUTTERFLY',b'PK\x03\x04',b'\x89PNG') if k in raw]
        print('%-34s %s printable=%.3f longest_run=%d hits=%s'%(tag,order,pr,best,hits))
flatpix=im.reshape(-1,3)
P=primes_upto(H*W-1)
for plane in (0,1):
    for name,ch in (('R',0),('G',1),('B',2)):
        report(f'pix[prime] {name} bit{plane}', (flatpix[P,ch]>>plane)&1)
    report(f'pix[prime] RGB bit{plane}', ((flatpix[P]>>plane)&1).ravel())
    # column-major pixel order
    cm=im.transpose(1,0,2).reshape(-1,3)
    report(f'colmajor pix[prime] RGB bit{plane}', ((cm[P]>>plane)&1).ravel())
flat=im.ravel()
P2=primes_upto(flat.size-1)
for plane in (0,1):
    report(f'bytes[prime] bit{plane}', (flat[P2]>>plane)&1)
# 1-based prime positions (pixel n = index n-1)
report('pix[prime-1] RGB bit0', ((flatpix[P-1]>>0)&1).ravel())
report('bytes[prime-1] bit0', (flat[P2-1])&1)
# whole byte values at prime pixel positions as ASCII? (R values)
for name,ch in (('R',0),('G',1),('B',2)):
    v=flatpix[P[:2000],ch]
    print('raw',name,'values at prime pixels printable %.3f'%np.mean((v>=32)&(v<127)))
