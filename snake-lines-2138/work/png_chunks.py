# List PNG chunks, text chunks, trailing data after IEND
import sys, struct, zlib
for fn in sys.argv[1:]:
    b = open(fn,'rb').read()
    print('==', fn, len(b))
    assert b[:8] == b'\x89PNG\r\n\x1a\n'
    i = 8; idat = 0; nidat = 0
    while i < len(b):
        n, = struct.unpack('>I', b[i:i+4]); t = b[i+4:i+8]; d = b[i+8:i+8+n]
        crc, = struct.unpack('>I', b[i+8+n:i+12+n])
        ok = (zlib.crc32(t+d) & 0xffffffff) == crc
        if t == b'IDAT':
            idat += n; nidat += 1
        else:
            print(t, n, 'crcok' if ok else 'CRCBAD', d[:200] if t not in (b'IHDR',) else struct.unpack('>IIBBBBB', d))
        i += 12 + n
        if t == b'IEND': break
    print('IDAT chunks', nidat, 'bytes', idat)
    print('trailing bytes after IEND:', len(b) - i, b[i:i+200])
