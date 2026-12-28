"""Pure-Python OpenPGP inspection + Ed25519 verification (no gpg, no crypto libs).

Usage: python3.11 -I pgp_inspect.py <pubkey.asc> <clearsigned.asc> <out.json>

- parses the armored public key (tag 6 / 13 / 2 / 14 / 2 packets) and the
  signature inside a cleartext-signed message
- computes v4 fingerprints / key IDs (SHA-1 over 0x99 || len16 || body)
- decodes signature subpackets, incl. the "manu" notation
- verifies all three Ed25519 signatures (UID self-cert 0x13, subkey binding 0x18,
  and the clearsigned text 0x01) with a reference RFC 8032 implementation
"""
import sys, re, base64, hashlib, struct, json, datetime

# ---------------------------------------------------------------- armor / packets
def dearmor(text, kind):
    m = re.search(r'-----BEGIN PGP %s-----\r?\n(.*?)-----END PGP %s-----' % (kind, kind), text, re.S)
    body = m.group(1)
    lines = [l.strip() for l in body.splitlines()]
    # skip armor headers (until blank line)
    if '' in lines:
        lines = lines[lines.index('') + 1:]
    b64 = ''.join(l for l in lines if l and not l.startswith('='))
    crc = [l for l in lines if l.startswith('=')]
    data = base64.b64decode(b64)
    return data, (crc[0][1:] if crc else None)

def crc24(data):
    crc = 0xB704CE
    for b in data:
        crc ^= b << 16
        for _ in range(8):
            crc <<= 1
            if crc & 0x1000000:
                crc ^= 0x1864CFB
    return crc & 0xFFFFFF

def packets(data):
    i = 0
    while i < len(data):
        ctb = data[i]; i += 1
        assert ctb & 0x80
        if ctb & 0x40:                      # new format
            tag = ctb & 0x3F
            l0 = data[i]; i += 1
            if l0 < 192: ln = l0
            elif l0 < 224: ln = ((l0 - 192) << 8) + data[i] + 192; i += 1
            elif l0 == 255: ln = struct.unpack('>I', data[i:i+4])[0]; i += 4
            else: raise ValueError('partial length not supported')
        else:                               # old format
            tag = (ctb >> 2) & 0x0F; lt = ctb & 3
            n = [1, 2, 4][lt]
            ln = int.from_bytes(data[i:i+n], 'big'); i += n
        yield tag, data[i:i+ln], ctb
        i += ln

def mpi(b, i):
    bits = struct.unpack('>H', b[i:i+2])[0]; n = (bits + 7) // 8
    return b[i+2:i+2+n], bits, i + 2 + n

def ts(t):
    return datetime.datetime.fromtimestamp(t, datetime.timezone.utc).strftime('%Y-%m-%d %H:%M:%S UTC')

OIDS = {'2b06010401da470f01': 'Ed25519 (1.3.6.1.4.1.11591.15.1)',
        '2b060104019755010501': 'Curve25519 (1.3.6.1.4.1.3029.1.5.1)'}
PK_ALG = {1: 'RSA', 18: 'ECDH', 19: 'ECDSA', 22: 'EdDSA (legacy)', 27: 'Ed25519', 25: 'X25519'}
HASH = {1: 'MD5', 2: 'SHA-1', 3: 'RIPEMD-160', 8: 'SHA-256', 9: 'SHA-384', 10: 'SHA-512', 11: 'SHA-224'}
SYM = {7: 'AES-128', 8: 'AES-192', 9: 'AES-256', 2: '3DES', 13: 'Camellia-256'}
ZIP = {0: 'none', 1: 'ZIP', 2: 'ZLIB', 3: 'BZip2'}
AEAD = {1: 'EAX', 2: 'OCB', 3: 'GCM'}
SIGTYPE = {0x00: 'binary document', 0x01: 'canonical text document', 0x13: 'positive UID certification',
           0x18: 'subkey binding'}

def parse_pubkey(body):
    ver, created, alg = body[0], struct.unpack('>I', body[1:5])[0], body[5]
    d = dict(version=ver, created=created, created_utc=ts(created), algo=PK_ALG.get(alg, alg))
    i = 6
    if alg in (18, 19, 22):
        ol = body[i]; oid = body[i+1:i+1+ol].hex(); i += 1 + ol
        d['curve'] = OIDS.get(oid, oid)
        q, bits, i = mpi(body, i); d['point'] = q.hex(); d['point_bits'] = bits
        if alg == 18:
            kl = body[i]; kdf = body[i+1:i+1+kl]
            d['kdf'] = dict(hash=HASH.get(kdf[1], kdf[1]), cipher=SYM.get(kdf[2], kdf[2]))
    fp = hashlib.sha1(b'\x99' + struct.pack('>H', len(body)) + body).hexdigest().upper()
    d['fingerprint'] = fp; d['keyid'] = fp[-16:]
    return d

def parse_subpackets(b):
    out = []; i = 0
    while i < len(b):
        l0 = b[i]; i += 1
        if l0 < 192: ln = l0
        elif l0 < 255: ln = ((l0 - 192) << 8) + b[i] + 192; i += 1
        else: ln = struct.unpack('>I', b[i:i+4])[0]; i += 4
        t = b[i] & 0x7F; crit = bool(b[i] & 0x80); v = b[i+1:i+ln]; i += ln
        e = dict(type=t, critical=crit)
        if t == 2: e.update(name='signature creation time', value=ts(struct.unpack('>I', v)[0]))
        elif t == 9:
            s = struct.unpack('>I', v)[0]
            e.update(name='key expiration time', seconds=s, value='%d s after key creation' % s)
        elif t == 11: e.update(name='preferred symmetric', value=[SYM.get(x, x) for x in v])
        elif t == 16: e.update(name='issuer key ID', value=v.hex().upper())
        elif t == 20:
            flags = v[:4]; nl, vl = struct.unpack('>HH', v[4:8])
            nm = v[8:8+nl].decode(); val = v[8+nl:8+nl+vl].decode()
            e.update(name='notation data', flags=flags.hex(), human_readable=bool(flags[0] & 0x80),
                     notation_name=nm, notation_value=val)
        elif t == 21: e.update(name='preferred hash', value=[HASH.get(x, x) for x in v])
        elif t == 22: e.update(name='preferred compression', value=[ZIP.get(x, x) for x in v])
        elif t == 23: e.update(name='key server preferences', value=v.hex() + (' (no-modify)' if v[0] & 0x80 else ''))
        elif t == 27:
            f = v[0]; names = [n for bit, n in ((1, 'certify'), (2, 'sign'), (4, 'encrypt comms'), (8, 'encrypt storage'),
                                                 (0x20, 'authenticate')) if f & bit]
            e.update(name='key flags', value='%02X ' % f + '/'.join(names))
        elif t == 30: e.update(name='features', value='%02X (MDC%s%s)' % (v[0], ', AEAD' if v[0] & 2 else '', ', v5 keys' if v[0] & 4 else ''))
        elif t == 33: e.update(name='issuer fingerprint', value=v[1:].hex().upper())
        elif t == 34: e.update(name='preferred AEAD', value=[AEAD.get(x, x) for x in v])
        else: e.update(name='?', value=v.hex())
        out.append(e)
    return out

def parse_sig(body):
    ver, st, pk, ha = body[0], body[1], body[2], body[3]
    hl = struct.unpack('>H', body[4:6])[0]; hashed = body[6:6+hl]
    i = 6 + hl; ul = struct.unpack('>H', body[i:i+2])[0]; unhashed = body[i+2:i+2+ul]; i += 2 + ul
    left16 = body[i:i+2].hex(); i += 2
    r, rb, i = mpi(body, i); s, sb, i = mpi(body, i)
    return dict(version=ver, sigtype='0x%02X %s' % (st, SIGTYPE.get(st, '')), pkalgo=PK_ALG.get(pk, pk),
                hash=HASH.get(ha, ha), hashed=parse_subpackets(hashed), unhashed=parse_subpackets(unhashed),
                left16=left16, r=r.hex(), s=s.hex(), _trailer_src=body[:6+hl], _ha=ha, _r=r, _s=s)

# ---------------------------------------------------------------- Ed25519 (RFC 8032 reference)
p = 2**255 - 19
L = 2**252 + 27742317777372353535851937790883648493
d_ = -121665 * pow(121666, p - 2, p) % p
I_ = pow(2, (p - 1) // 4, p)
def inv(x): return pow(x, p - 2, p)
def xrecover(y):
    xx = (y*y - 1) * inv(d_*y*y + 1)
    x = pow(xx, (p + 3) // 8, p)
    if (x*x - xx) % p: x = x * I_ % p
    if x % 2: x = p - x
    return x
By = 4 * inv(5) % p; Bx = xrecover(By); B = (Bx, By, 1, Bx * By % p)
def add(P, Q):
    x1, y1, z1, t1 = P; x2, y2, z2, t2 = Q
    A = (y1 - x1) * (y2 - x2) % p; Bb = (y1 + x1) * (y2 + x2) % p
    C = t1 * 2 * d_ * t2 % p; D = z1 * 2 * z2 % p
    E, F, G, H = Bb - A, D - C, D + C, Bb + A
    return (E*F % p, G*H % p, F*G % p, E*H % p)
def mul(s, P):
    Q = (0, 1, 1, 0)
    while s:
        if s & 1: Q = add(Q, P)
        P = add(P, P); s >>= 1
    return Q
def enc(P):
    x, y, z, _ = P; zi = inv(z); x, y = x * zi % p, y * zi % p
    return (y | ((x & 1) << 255)).to_bytes(32, 'little')
def dec(b):
    y = int.from_bytes(b, 'little'); sign = y >> 255; y &= (1 << 255) - 1
    x = xrecover(y)
    if (x & 1) != sign: x = p - x
    return (x, y, 1, x * y % p)
def ed25519_verify(pub, msg, sig):
    R, S = sig[:32], int.from_bytes(sig[32:], 'little')
    if S >= L: return False
    A = dec(pub)
    h = int.from_bytes(hashlib.sha512(R + pub + msg).digest(), 'little') % L
    return enc(mul(S, B)) == enc(add(dec(R), mul(h, A)))

# ---------------------------------------------------------------- hashing helpers
def sig_digest(prefix_bytes, sig):
    trailer = sig['_trailer_src']
    h = {8: hashlib.sha256, 10: hashlib.sha512, 9: hashlib.sha384}[sig['_ha']]()
    h.update(prefix_bytes); h.update(trailer); h.update(b'\x04\xff' + struct.pack('>I', len(trailer)))
    return h.digest()

def keyhash(body):
    return b'\x99' + struct.pack('>H', len(body)) + body

def check(pubpoint, sig, digest):
    pub = bytes.fromhex(pubpoint)[1:]          # strip 0x40 native-point prefix
    rs = sig['_r'].rjust(32, b'\0') + sig['_s'].rjust(32, b'\0')
    ok_left16 = digest[:2].hex() == sig['left16']
    return dict(left16_matches=ok_left16, ed25519_valid=ed25519_verify(pub, digest, rs), digest_sha512=digest.hex())

def main():
    keytxt = open(sys.argv[1]).read(); msgtxt = open(sys.argv[2]).read()
    kdata, kcrc = dearmor(keytxt, 'PUBLIC KEY BLOCK')
    out = dict(armor_crc24_ok=(base64.b64encode(crc24(kdata).to_bytes(3, 'big')).decode() == kcrc), packets=[])
    pk = uid = sub = None; pkbody = uidbody = subbody = None
    for tag, body, ctb in packets(kdata):
        if tag == 6: pk = parse_pubkey(body); pkbody = body; out['packets'].append(dict(tag=6, name='public key', **pk))
        elif tag == 13: uidbody = body; out['packets'].append(dict(tag=13, name='user ID', uid=body.decode()))
        elif tag == 14: sub = parse_pubkey(body); subbody = body; out['packets'].append(dict(tag=14, name='public subkey', **sub))
        elif tag == 2:
            s = parse_sig(body)
            if subbody is None:      # UID certification
                pre = keyhash(pkbody) + b'\xb4' + struct.pack('>I', len(uidbody)) + uidbody
            else:                    # subkey binding
                pre = keyhash(pkbody) + keyhash(subbody)
            s['verification'] = check(pk['point'], s, sig_digest(pre, s))
            out['packets'].append(dict(tag=2, name='signature', **{k: v for k, v in s.items() if not k.startswith('_')}))
    # clearsigned message
    m = re.search(r'-----BEGIN PGP SIGNED MESSAGE-----\r?\n(.*?)\r?\n\r?\n(.*?)\r?\n-----BEGIN PGP SIGNATURE-----', msgtxt, re.S)
    headers, text = m.group(1), m.group(2)
    lines = [re.sub(r'^- ', '', l).rstrip(' \t\r') for l in text.split('\n')]
    canon = '\r\n'.join(lines).encode('utf-8')
    sdata, scrc = dearmor(msgtxt, 'SIGNATURE')
    (tag, body, ctb), = list(packets(sdata))
    s = parse_sig(body)
    s['verification'] = check(pk['point'], s, sig_digest(canon, s))
    out['clearsigned'] = dict(armor_headers=headers, signed_text=text, armor_crc24_ok=(base64.b64encode(crc24(sdata).to_bytes(3, 'big')).decode() == scrc),
                              signature={k: v for k, v in s.items() if not k.startswith('_')})
    # tamper test: flip one character
    bad = canon.replace(b'BEGUN', b'BEGAN')
    out['clearsigned']['tamper_test_BEGUN_to_BEGAN_valid'] = check(pk['point'], s, sig_digest(bad, s))['ed25519_valid']
    json.dump(out, open(sys.argv[3], 'w'), indent=1)
    # summary
    print('armor CRC ok:', out['armor_crc24_ok'], out['clearsigned']['armor_crc24_ok'])
    for pkt in out['packets']:
        if pkt['tag'] in (6, 14): print(pkt['name'], pkt['algo'], pkt.get('curve'), pkt['created_utc'], 'fpr', pkt['fingerprint'], 'keyid', pkt['keyid'])
        if pkt['tag'] == 13: print('uid', pkt['uid'])
        if pkt['tag'] == 2: print('sig', pkt['sigtype'], pkt['verification']['left16_matches'], pkt['verification']['ed25519_valid'])
    cs = out['clearsigned']['signature']
    print('clearsigned sig', cs['sigtype'], cs['hash'], cs['verification']['left16_matches'], cs['verification']['ed25519_valid'],
          '| tamper valid?', out['clearsigned']['tamper_test_BEGUN_to_BEGAN_valid'])
    for sp in cs['hashed']:
        print('  ', sp['name'], sp.get('value', ''), sp.get('notation_name', ''), sp.get('notation_value', ''))

if __name__ == '__main__':
    main()
