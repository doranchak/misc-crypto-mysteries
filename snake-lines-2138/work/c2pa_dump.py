# Minimal JUMBF + CBOR dumper for the C2PA manifest (caBX chunk) of the layer2 PNG
import sys, struct, json
def cbor(b, i=0):
    ib = b[i]; mt = ib >> 5; ai = ib & 31; i += 1
    def arg(ai, i):
        if ai < 24: return ai, i
        n = {24: 1, 25: 2, 26: 4, 27: 8}[ai]
        return int.from_bytes(b[i:i+n], 'big'), i + n
    if mt == 7:
        if ai == 20: return False, i
        if ai == 21: return True, i
        if ai == 22: return None, i
        if ai == 25: return struct.unpack('>e', b[i:i+2])[0], i + 2
        if ai == 26: return struct.unpack('>f', b[i:i+4])[0], i + 4
        if ai == 27: return struct.unpack('>d', b[i:i+8])[0], i + 8
        return ('simple', ai), i
    v, i = arg(ai, i)
    if mt == 0: return v, i
    if mt == 1: return -1 - v, i
    if mt == 2: return b[i:i+v].hex() if v <= 64 else f'<{v} bytes>', i + v
    if mt == 3: return b[i:i+v].decode('utf-8', 'replace'), i + v
    if mt == 4:
        out = []
        for _ in range(v):
            x, i = cbor(b, i); out.append(x)
        return out, i
    if mt == 5:
        out = {}
        for _ in range(v):
            k, i = cbor(b, i); x, i = cbor(b, i); out[str(k)] = x
        return out, i
    if mt == 6:
        x, i = cbor(b, i); return {'tag': v, 'val': x}, i
def boxes(b, depth=0):
    i = 0
    while i + 8 <= len(b):
        n, = struct.unpack('>I', b[i:i+4]); t = b[i+4:i+8].decode('latin1')
        body = b[i+8:i+n]
        if t == 'jumb':
            print('  ' * depth + 'jumb'); boxes(body, depth + 1)
        elif t == 'jumd':
            label = body[17:].split(b'\x00')[0].decode('latin1', 'replace')
            print('  ' * depth + 'jumd label=' + label)
        elif t == 'cbor':
            try:
                v, _ = cbor(body)
                print('  ' * depth + 'cbor ' + json.dumps(v, default=str)[:3000])
            except Exception as e:
                print('  ' * depth + 'cbor <err %s> %d bytes' % (e, len(body)))
        else:
            print('  ' * depth + t, len(body))
        i += n
boxes(open(sys.argv[1], 'rb').read())
