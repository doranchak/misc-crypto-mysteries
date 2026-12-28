"""zsteg-style scan: many channel/bit/order combos; report printable runs & magic signatures.
Also scans with row 0 excluded (to look for a second payload elsewhere)."""
import sys, json, numpy as np
from PIL import Image
a = np.array(Image.open(sys.argv[1]))
MAGIC = {b'PK\x03\x04':'zip', b'\x89PNG':'png', b'\xff\xd8\xff':'jpeg', b'GIF8':'gif', b'%PDF':'pdf', b'7z\xbc\xaf':'7z',
         b'Rar!':'rar', b'\x1f\x8b':'gzip', b'BZh':'bzip2', b'-----BEGIN':'pgp-armor', b'\x85\x01':'pgp-pkesk?', b'\x8c\x0d':'pgp-skesk', b'OggS':'ogg', b'RIFF':'riff', b'ID3':'mp3'}
def stream(img, chans, bit, msb_first, order):
    x = img if order=='xy' else img.transpose(1,0,2)
    sel = x[:,:,chans].reshape(-1)
    bits = (sel >> bit) & 1
    n = len(bits)//8*8
    return np.packbits(bits[:n], bitorder='big' if msb_first else 'little').tobytes()
def longest_printable(b):
    best=cur=0; bs=0; s=0
    for i,c in enumerate(b):
        if 32<=c<127 or c in (9,10,13): cur+=1
        else:
            if cur>best: best,bs=cur,i-cur
            cur=0
    if cur>best: best,bs=cur,len(b)-cur
    return best,bs
res=[]
for label, img in (('full', a), ('rows1+', a[1:])):
    for chname, chans in (('r',[0]),('g',[1]),('b',[2]),('rgb',[0,1,2]),('bgr',[2,1,0])):
        for bit in range(0,8):
            for msb in (True, False):
                for order in ('xy','yx'):
                    by = stream(img, chans, bit, msb, order)
                    head = by[:4096]
                    lp, at = longest_printable(head)
                    mg = [v for k,v in MAGIC.items() if head.startswith(k)]
                    nz = sum(1 for c in head if c)
                    res.append(dict(img=label,ch=chname,bit=bit,msb=msb,order=order,longest_print=lp,at=at,magic=mg,
                                    preview=head[at:at+40].decode('latin1') if lp>=16 else ''))
hits=[r for r in res if r['longest_print']>=16 or r['magic']]
print('configs scanned', len(res), 'with printable run>=16 or magic:', len(hits))
for r in sorted(hits, key=lambda r:-r['longest_print'])[:15]:
    print(r)
json.dump(res, open(sys.argv[2],'w'), indent=0)
