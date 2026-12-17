# Follow-up post r/ciphers 1ym8rzb ("Butterfly" / "You"), image src/evpggjjx3x7i1.png.
import struct, sys, zlib, os
fn = (sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'src', 'evpggjjx3x7i1.png'))
b = open(fn, 'rb').read()
print('size', len(b), 'sig', b[:8].hex())
i = 8
while i < len(b):
    n = struct.unpack('>I', b[i:i+4])[0]; t = b[i+4:i+8].decode('latin1')
    data = b[i+8:i+8+n]
    extra = ''
    if t == 'IHDR':
        w, h, bd, ct, cm, fm, il = struct.unpack('>IIBBBBB', data); extra = f'{w}x{h} bitdepth {bd} colortype {ct} interlace {il}'
    elif t in ('tEXt', 'iTXt', 'zTXt', 'eXIf', 'iCCP', 'sRGB', 'gAMA', 'pHYs', 'cHRM', 'tIME', 'caBX', 'c2pa'):
        extra = repr(data[:300])
    if t != 'IDAT': print(i, t, n, extra)
    i += 12 + n
    if t == 'IEND': break
idat = sum(1 for _ in [0])
print('end offset', i, 'trailing bytes', len(b) - i)
if len(b) > i: print(repr(b[i:i+200]))
