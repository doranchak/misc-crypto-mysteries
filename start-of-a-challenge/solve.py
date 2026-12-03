#!/usr/bin/env python3
"""Reproduce every step of the "Start of a challenge" chain from the archived files.

  images/Good_job.png             JAB Code (8 colours, 25x25 modules)   -> decimal ASCII digits
  digits                          decimal ASCII                         -> frame.png URL
  images/frame.png                QR, dark modules drawn (252,255,255)  -> WIFI:...P:https://ecosia-b.glitch.me/
  ecosia-b.glitch.me (archived)   HTML comment                          -> 77726f6e6720776179.png URL
  images/77726f6e6720776179.png   pixels = decoy Base64; bytes after IEND = runs of 0xA4 ('¤')
  run lengths                     ASCII codes                           -> hex string
  hex string                      bytes                                 -> 3-digit base-15 numbers
  base-15 numbers                 character codes                       -> Base64
  Base64                          bytes                                 -> Caesar text
  Caesar (shift back 7)           English                               -> final message

Pure standard library (no PIL needed).  Writes data/chain.json for build_index.py.
Run:  python3 solve.py
"""
import base64
import datetime as dt
import json
import math
import os
import re
import struct
import zlib
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
IMG = os.path.join(HERE, 'images')


# ---------------------------------------------------------------- PNG helpers
def png_chunks(data):
    assert data[:8] == b'\x89PNG\r\n\x1a\n'
    p, out = 8, []
    while p < len(data):
        n, = struct.unpack('>I', data[p:p + 4])
        t = data[p + 4:p + 8]
        out.append((t, data[p + 8:p + 8 + n], p))
        p += 12 + n
        if t == b'IEND':
            break
    return out, p  # p = offset just past IEND


def png_pixels(data):
    chunks, _ = png_chunks(data)
    ihdr = next(c for t, c, _ in chunks if t == b'IHDR')
    w, h, bd, ct, _, _, il = struct.unpack('>IIBBBBB', ihdr)
    assert bd == 8 and il == 0 and ct in (2, 6)
    bpp = 3 if ct == 2 else 4
    raw = zlib.decompress(b''.join(c for t, c, _ in chunks if t == b'IDAT'))
    stride, rows, prev, i = w * bpp, [], bytearray(w * bpp), 0
    for _ in range(h):
        f = raw[i]; i += 1
        line = bytearray(raw[i:i + stride]); i += stride
        for x in range(stride):
            a = line[x - bpp] if x >= bpp else 0
            b = prev[x]
            c = prev[x - bpp] if x >= bpp else 0
            if f == 1:
                line[x] = (line[x] + a) & 255
            elif f == 2:
                line[x] = (line[x] + b) & 255
            elif f == 3:
                line[x] = (line[x] + (a + b) // 2) & 255
            elif f == 4:
                pp = a + b - c
                pa, pb, pc = abs(pp - a), abs(pp - b), abs(pp - c)
                line[x] = (line[x] + (a if pa <= pb and pa <= pc else b if pb <= pc else c)) & 255
        rows.append([tuple(line[x * bpp:x * bpp + 3]) for x in range(w)])
        prev = line
    return w, h, rows


def snowflake_time(s):
    return dt.datetime.fromtimestamp(((int(s) >> 22) + 1420070400000) / 1000, dt.timezone.utc)


# ---------------------------------------------------------------- step 1: JAB Code
COLOUR_NAMES = {(0, 0, 0): 'K', (0, 0, 255): 'B', (0, 255, 0): 'G', (0, 255, 255): 'C',
                (255, 0, 0): 'R', (255, 0, 255): 'M', (255, 255, 0): 'Y', (255, 255, 255): 'W'}


def jab_grid():
    w, h, rows = png_pixels(open(os.path.join(IMG, 'Good_job.png'), 'rb').read())
    assert (w, h) == (300, 300)
    grid = []
    for my in range(25):
        grid.append(''.join(COLOUR_NAMES[rows[my * 12 + 6][mx * 12 + 6]] for mx in range(25)))
    # every pixel of every 12x12 module is the same colour
    for my in range(25):
        for mx in range(25):
            cs = {rows[my * 12 + yy][mx * 12 + xx] for yy in range(12) for xx in range(12)}
            assert len(cs) == 1
    return grid


# digits reported by two independent scans of the JAB Code, read from the archived Reddit text:
#   u/Willox25565, comment fjz74on in r/codes ffj2k8 (2020-03-09)
#   u/Heyhey37 via jabcode.org/scan, post r/codes uq4lwv (2022-05-15)
def reported_scans():
    comments = json.load(open(os.path.join(HERE, 'data', 'reddit_comments.json')))
    posts = json.load(open(os.path.join(HERE, 'data', 'reddit_posts.json')))
    c = next(x for x in comments if x['id'] == 'fjz74on')['body']
    p = next(x for x in posts if x['id'] == 'uq4lwv')['selftext']
    longest = lambda t: max(re.findall(r'\d{100,}', t), key=len)
    return longest(c), longest(p)


SCAN_2020, SCAN_2022 = reported_scans()


def decimal_ascii(digits):
    """Printable ASCII codes are 32..126: a code starting with '1' has 3 digits, else 2."""
    out, groups, i = [], [], 0
    while i < len(digits):
        n = 3 if digits[i] == '1' else 2
        g = digits[i:i + n]
        groups.append(g)
        out.append(chr(int(g)))
        i += n
    return ''.join(out), groups


# ---------------------------------------------------------------- step 2: QR in frame.png
def qr_read(bits_grid):
    """Minimal reader for this version-4 QR: unmask, de-interleave, parse ECI + byte mode,
    and return everything after the payload so padding can be inspected."""
    N = len(bits_grid)
    M = bits_grid
    ver = (N - 17) // 4
    fmt_bits = [M[8][i] for i in (0, 1, 2, 3, 4, 5, 7, 8)] + [M[i][8] for i in (7, 5, 4, 3, 2, 1, 0)]
    fmt = int(''.join(map(str, fmt_bits)), 2) ^ 0b101010000010010
    ecl = {1: 'L', 0: 'M', 3: 'Q', 2: 'H'}[fmt >> 13]
    mask = (fmt >> 10) & 7
    masks = [lambda r, c: (r + c) % 2 == 0, lambda r, c: r % 2 == 0, lambda r, c: c % 3 == 0,
             lambda r, c: (r + c) % 3 == 0, lambda r, c: (r // 2 + c // 3) % 2 == 0,
             lambda r, c: (r * c) % 2 + (r * c) % 3 == 0,
             lambda r, c: ((r * c) % 2 + (r * c) % 3) % 2 == 0,
             lambda r, c: ((r + c) % 2 + (r * c) % 3) % 2 == 0]
    func = [[False] * N for _ in range(N)]

    def mark(r0, c0, hh, ww):
        for r in range(r0, r0 + hh):
            for c in range(c0, c0 + ww):
                if 0 <= r < N and 0 <= c < N:
                    func[r][c] = True
    mark(0, 0, 9, 9); mark(0, N - 8, 9, 8); mark(N - 8, 0, 8, 9)
    for i in range(N):
        func[6][i] = func[i][6] = True
    mark(N - 9, N - 9, 5, 5)  # single alignment pattern (version 2-6)
    bits, c, up = [], N - 1, True
    while c > 0:
        if c == 6:
            c -= 1
        for r in (range(N - 1, -1, -1) if up else range(N)):
            for cc in (c, c - 1):
                if not func[r][cc]:
                    bits.append(M[r][cc] ^ (1 if masks[mask](r, cc) else 0))
        up = not up
        c -= 2
    cw = [int(''.join(map(str, bits[i:i + 8])), 2) for i in range(0, len(bits) // 8 * 8, 8)]
    blocks = {'L': [80], 'M': [32, 32], 'Q': [24, 24], 'H': [9, 9, 9, 9]}[ecl]
    data = [[] for _ in blocks]
    k = 0
    for i in range(max(blocks)):
        for b in range(len(blocks)):
            if i < blocks[b]:
                data[b].append(cw[k]); k += 1
    stream = sum(data, [])
    bs = ''.join(f'{x:08b}' for x in stream)
    p, eci = 0, None
    if bs[p:p + 4] == '0111':            # ECI
        eci = int(bs[p + 4:p + 12], 2); p += 12
    assert bs[p:p + 4] == '0100'         # byte mode
    n = int(bs[p + 4:p + 12], 2); p += 12
    payload = bytes(int(bs[p + 8 * i:p + 8 * i + 8], 2) for i in range(n)); p += 8 * n
    term = bs[p:p + 4]; p += 4
    p += (-p) % 8
    pad = [int(bs[i:i + 8], 2) for i in range(p, len(bs) - 7, 8)]
    return {'version': ver, 'ecl': ecl, 'mask': mask, 'eci': eci, 'payload': payload.decode(),
            'terminator': term, 'pad_bytes': [f'{x:02X}' for x in pad]}


def frame_qr():
    data = open(os.path.join(IMG, 'frame.png'), 'rb').read()
    chunks, _ = png_chunks(data)
    w, h, rows = png_pixels(data)
    colours = Counter(px for r in rows for px in r)
    grid = [[0 if px == (255, 255, 255) else 1 for px in r] for r in rows]
    meta = {}
    for t, c, _ in chunks:
        if t == b'tIME':
            meta['tIME'] = '%04d-%02d-%02d %02d:%02d:%02d UTC' % struct.unpack('>HBBBBB', c)
        if t == b'zTXt':
            k = c.index(b'\0')
            txt = zlib.decompress(c[k + 2:]).decode()
            exif = bytes.fromhex(''.join(txt.split('\n')[3:]))
            meta['exif_strings'] = [s.decode() for s in re.findall(rb'[ -~]{6,}', exif[:300])][:3]
    return {'size': [w, h], 'colours': {str(k): v for k, v in colours.items()},
            'grid': [''.join('#' if b else '.' for b in r) for r in grid],
            'qr': qr_read(grid), 'meta': meta}


# ---------------------------------------------------------------- step 4: the "wrong way" PNG
def wrong_way():
    data = open(os.path.join(IMG, '77726f6e6720776179.png'), 'rb').read()
    chunks, end = png_chunks(data)
    w, h, rows = png_pixels(data)
    bits = ''.join('1' if px == (0, 0, 0) else '0' for r in rows for px in r)
    decoy_b64 = bytes(int(bits[i:i + 8], 2) for i in range(0, len(bits), 8)).decode()
    decoy = base64.b64decode(decoy_b64).decode()
    trailer = data[end:]
    assert set(trailer) <= {0x0A, 0x20, 0xA4}
    lines = trailer.split(b'\n')
    runs = [len(r) for r in lines[-1].split(b' ')]
    return {'png_bytes': end, 'file_bytes': len(data), 'size': [w, h], 'bits': bits,
            'decoy_b64': decoy_b64, 'decoy': decoy, 'trailer_lines': [len(l) for l in lines],
            'runs': runs, 'name_hex': bytes.fromhex('77726f6e6720776179').decode()}


def caesar(text, k):
    out = []
    for ch in text:
        if 'a' <= ch <= 'z':
            out.append(chr((ord(ch) - 97 + k) % 26 + 97))
        elif 'A' <= ch <= 'Z':
            out.append(chr((ord(ch) - 65 + k) % 26 + 65))
        else:
            out.append(ch)
    return ''.join(out)


def chain_from_runs(runs):
    s_hex = ''.join(map(chr, runs))                       # run lengths are ASCII codes
    s_b15 = bytes.fromhex(s_hex).decode()                 # ... of a hex string
    body = s_b15.rstrip('\n')
    assert len(body) % 3 == 0 and 'f' not in body         # digits 0-9a-e only: base 15
    triples = [body[i:i + 3] for i in range(0, len(body), 3)]
    codes = [int(t, 15) for t in triples]
    b64 = ''.join(map(chr, codes))
    caesar_text = base64.b64decode(b64.strip() + '=' * (-len(b64.strip()) % 4)).decode()
    return s_hex, s_b15, triples, codes, b64, caesar_text


# ---------------------------------------------------------------- how base 15 shows itself
def base15_evidence(triples):
    v = [int(t, 16) for t in triples]           # what you get if you read the triples as hex
    v = [x for x in v if x != 10]
    def ioc(x):
        c = Counter(x); n = len(x)
        return sum(k * (k - 1) for k in c.values()) / (n * (n - 1))
    periods = {p: round(sum(ioc(v[i::p]) for i in range(p)) / p, 4) for p in range(1, 17)}
    s = ''.join(map(chr, v))
    reps = {}
    for n in (4, 6):
        for i in range(len(s) - n + 1):
            reps.setdefault(s[i:i + n], []).append(i)
    reps = {k: p for k, p in reps.items() if len(p) > 1}
    ok = all(int(t, 16) == int(t, 15) + int(t, 15) // 15 for t in triples)
    return {'hex_values': v, 'ioc_by_period': periods, 'repeats': reps, 'identity_holds': ok,
            'distinct': len(set(v)), 'min': min(v), 'max': max(v)}


def main():
    jab = jab_grid()
    assert SCAN_2020 == SCAN_2022
    url1, groups = decimal_ascii(SCAN_2020)
    assert url1 == 'https://cdn.discordapp.com/attachments/630438938464485387/685950690560180290/frame.png'
    fq = frame_qr()
    assert fq['qr']['payload'] == 'WIFI:T:nopass;S:;P:https://ecosia-b.glitch.me/;H:true;'
    ww = wrong_way()
    s_hex, s_b15, triples, codes, b64, ctext = chain_from_runs(ww['runs'])
    plain = caesar(ctext, -7)
    assert base64.b64encode(ctext.encode()).decode().rstrip('=') == b64.strip()
    ev = base15_evidence(triples)
    ids = {'channel 630438938464485387': '630438938464485387',
           'frame.png upload': '685950690560180290',
           '77726f6e6720776179.png upload': '686279955247530006',
           'channel 374241501301047307': '374241501301047307',
           'Decode_Me.zip upload': '686292467347357696',
           'Good_job.png re-upload (2022)': '975355442945486878',
           'step-4 explanation screenshot (2022)': '975695531055652944'}
    snow = {k: snowflake_time(v).strftime('%Y-%m-%d %H:%M:%S UTC') for k, v in ids.items()}
    out = {'jab_grid': jab, 'digits': SCAN_2020, 'digit_groups': groups, 'url1': url1,
           'frame': fq, 'wrong_way': ww, 'hex_string': s_hex, 'base15_string': s_b15,
           'triples': triples, 'codes': codes, 'base64': b64, 'caesar_text': ctext,
           'caesar_shift': 7, 'plaintext': plain, 'evidence': ev, 'snowflakes': snow,
           'ecosia_comment': ('Nice! You thought of inspecting the fake Ecosia.org page. To keep decoding you '
                              'need this image \nI believe in you :D\nhttps://cdn.discordapp.com/attachments/'
                              '630438938464485387/686279955247530006/77726f6e6720776179.png')}
    json.dump(out, open(os.path.join(HERE, 'data', 'chain.json'), 'w'), indent=1)

    print('JAB digits ->', url1)
    print('frame.png QR ->', fq['qr']['payload'], '| version', fq['qr']['version'], fq['qr']['ecl'],
          'ECI', fq['qr']['eci'], '| pad', ' '.join(fq['qr']['pad_bytes'][:8]), '...')
    print('wrong-way pixels ->', ww['decoy_b64'], '->', ww['decoy'])
    print('trailer: %d bytes after IEND, %d runs, lengths %d..%d' % (
        ww['file_bytes'] - ww['png_bytes'], len(ww['runs']), min(ww['runs']), max(ww['runs'])))
    print('hex     :', s_hex[:60], '...')
    print('base 15 :', s_b15[:60], '...')
    print('base64  :', b64[:60], '...')
    print('caesar  :', ctext)
    print('shift -7:', plain)
    print('IoC by period (triples read as hex):', ev['ioc_by_period'])
    print('v == c + c//15 for every triple:', ev['identity_holds'])
    for k, v in snow.items():
        print(f'{k:40s} {v}')


if __name__ == '__main__':
    main()
