import struct, sys, zlib
f = open(sys.argv[1], 'rb').read()
assert f[:8] == b'\x89PNG\r\n\x1a\n'
p = 8
while p < len(f):
    n, = struct.unpack('>I', f[p:p+4]); t = f[p+4:p+8]; d = f[p+8:p+8+n]
    info = ''
    if t == b'IHDR':
        info = struct.unpack('>IIBBBBB', d)
    elif t in (b'tEXt',):
        info = d.decode('latin1')
    elif t == b'zTXt':
        k, rest = d.split(b'\0', 1); info = k.decode() + ': ' + zlib.decompress(rest[1:]).decode('latin1')
    elif t == b'iTXt':
        k, rest = d.split(b'\0', 1)
        cf, cm = rest[0], rest[1]; rest = rest[2:]
        lang, rest = rest.split(b'\0', 1); tk, rest = rest.split(b'\0', 1)
        txt = zlib.decompress(rest) if cf else rest
        info = k.decode() + ' | ' + txt.decode('utf8')
    if t != b'IDAT':
        print(p, t, n, info if not isinstance(info,str) else info[:3000])
    p += 12 + n
print('end', p, len(f), 'trailing', len(f)-p)
if p < len(f): print(repr(f[p:p+500]))
