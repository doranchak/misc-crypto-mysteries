"""List font + text records of the docProps/thumbnail.wmf Excel wrote on save.
Usage: python3 -I parse_wmf.py <thumbnail.wmf> <out.txt>
"""
import sys, struct
data = open(sys.argv[1], 'rb').read()
out = []
p = 0
if struct.unpack_from('<I', data, 0)[0] == 0x9AC6CDD7:
    out.append('placeable header: bbox %s inch=%d' % (struct.unpack_from('<4h', data, 6), struct.unpack_from('<H', data, 14)[0]))
    p = 22
typ, hsize, ver, size, nobj, maxrec, _ = struct.unpack_from('<HHHIHIH', data, p)
out.append('header type=%d ver=%#x size_words=%d nobjects=%d' % (typ, ver, size, nobj))
p += hsize * 2
names = {0x02FB: 'CREATEFONTINDIRECT', 0x0A32: 'EXTTEXTOUT', 0x0521: 'TEXTOUT', 0x012D: 'SELECTOBJECT', 0x0B41: 'DIBSTRETCHBLT', 0x0F43: 'STRETCHDIB', 0x0626:'ESCAPE'}
counts = {}
objs = {}          # object table slot -> font charset (fonts only)
cur_cs = 0
CS = {0: 'cp1252', 161: 'cp1253', 204: 'cp1251', 162: 'cp1254', 238: 'cp1250', 2: 'symbol'}
def free_slot():
    i = 0
    while i in objs: i += 1
    return i
while p < len(data):
    rsize, func = struct.unpack_from('<IH', data, p)
    if rsize == 0: break
    rec = data[p+6:p + rsize*2]
    counts[func] = counts.get(func, 0) + 1
    if func == 0x02FB:
        h, w, esc, ori, weight = struct.unpack_from('<5h', rec, 0)
        italic, underline, strike, charset, outp, clip, qual, pitch = rec[10:18]
        face = rec[18:].split(b'\0')[0].decode('latin1')
        objs[free_slot()] = ('font', charset)
        out.append('FONT face=%r height=%d weight=%d charset=%d' % (face, h, weight, charset))
    elif func in (0x02FA, 0x02FC, 0x0142, 0x06FF, 0x00F7, 0x01F9):   # other CreateXXX records
        objs[free_slot()] = ('other', None)
    elif func == 0x01F0:   # DELETEOBJECT
        objs.pop(struct.unpack_from('<H', rec, 0)[0], None)
    elif func == 0x012D:   # SELECTOBJECT
        o = objs.get(struct.unpack_from('<H', rec, 0)[0])
        if o and o[0] == 'font': cur_cs = o[1]
    elif func == 0x0A32:
        y, x, n, opts = struct.unpack_from('<hhhH', rec, 0)
        q = 8 + (8 if opts & 0x6 else 0)
        s = rec[q:q+n]
        cp = CS.get(cur_cs, 'cp1252')
        drawn = s.decode(cp, 'replace') if cp != 'symbol' else s.hex()
        out.append('EXTTEXTOUT x=%d y=%d charset=%d (%s) bytes=%s | drawn as: %s' % (x, y, cur_cs, cp, s.hex(), drawn))
    elif func == 0x0521:
        n = struct.unpack_from('<h', rec, 0)[0]
        s = rec[2:2+n]
        out.append('TEXTOUT n=%d %s | cp1251=%s' % (n, s.hex(), s.decode('cp1251', 'replace')))
    p += rsize * 2
out.append('record counts: ' + ', '.join('%s(%#06x)=%d' % (names.get(k, '?'), k, v) for k, v in sorted(counts.items())))
open(sys.argv[2], 'w').write('\n'.join(out) + '\n')
print('\n'.join(out))
