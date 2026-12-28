"""Walk PNG chunks, report text chunks, CRCs, IDAT stats, trailing data."""
import sys, struct, zlib, json, hashlib
p = sys.argv[1]
d = open(p,'rb').read()
assert d[:8] == b'\x89PNG\r\n\x1a\n'
i = 8; chunks=[]
while i < len(d):
    if i+8 > len(d): break
    ln, = struct.unpack('>I', d[i:i+4]); typ = d[i+4:i+8]
    data = d[i+8:i+8+ln]; crc, = struct.unpack('>I', d[i+8+ln:i+12+ln])
    ok = (zlib.crc32(typ+data) & 0xffffffff) == crc
    chunks.append(dict(off=i, type=typ.decode('latin1'), len=ln, crc_ok=ok))
    if typ in (b'tEXt', b'zTXt', b'iTXt', b'eXIf', b'iCCP', b'pHYs', b'gAMA', b'sRGB', b'cHRM', b'tIME', b'IHDR', b'bKGD', b'sBIT'):
        chunks[-1]['data_preview'] = data[:200].hex() if typ not in (b'tEXt',) else data[:300].decode('latin1')
    i += 12+ln
    if typ == b'IEND': break
print(json.dumps([c for c in chunks if c['type']!='IDAT'], indent=1))
idats=[c for c in chunks if c['type']=='IDAT']
print('IDAT count', len(idats), 'sizes', sorted(set(c['len'] for c in idats)), 'total', sum(c['len'] for c in idats), 'all crc ok', all(c['crc_ok'] for c in idats))
print('file size', len(d), 'end of IEND', i, 'trailing bytes', len(d)-i)
# decompress IDAT and check for extra data after zlib stream
raw = b''.join(d[c['off']+8:c['off']+8+c['len']] for c in idats)
do = zlib.decompressobj(); out = do.decompress(raw); 
print('decompressed', len(out), 'unused_data', len(do.unused_data), 'eof', do.eof)
w,h = struct.unpack('>II', d[16:24]); bd, ct = d[24], d[25]
print('w h bitdepth colortype', w,h,bd,ct, 'expected raw', h*(1+w*3))
from collections import Counter
filt = Counter(out[r*(1+w*3)] for r in range(h)); print('filter types', dict(filt))
