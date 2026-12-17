#!/usr/bin/env python3
"""Decode the two pasted comments in the f04cb "Decryptions of All Messages" thread.

ns7ew88: strip the line breaks and U+001F separators, drop the first character
(the stream starts in the middle of a 4-character Base64 group), decode.  The
result is SVG markup; it is wrapped in a minimal <svg> so it can be drawn.

nzl7517: map each character back to the byte that Windows-1252 shows that way,
then look for structure (repeats, printable share, simple XOR, Base64...).
Writes results/*.txt and results/ns7ew88_reconstructed.svg
"""
import base64, re, os, collections, json, math
HERE = os.path.dirname(os.path.abspath(__file__))
R = lambda *p: os.path.join(HERE, '..', *p)
out = []

# ---- ns7ew88
body = open(R('src', 'ns7ew88_body.txt')).read()
lines = body.split('\n')
out.append(f"ns7ew88: {len(body)} characters, {len(lines)} lines, line lengths {collections.Counter(len(l) for l in lines).most_common(4)}")
out.append(f"control characters: {sorted(set(hex(ord(c)) for c in body if ord(c) < 32))}; U+001F count {body.count(chr(31))}")
b64 = re.sub(r'[^A-Za-z0-9+/=]', '', body)
out.append(f"Base64 characters: {len(b64)}")
for off in range(4):
    s = b64[off:]
    t = base64.b64decode(s[:len(s) // 4 * 4])
    printable = sum(32 <= x < 127 for x in t) / len(t)
    out.append(f"  offset {off}: {len(t)} bytes, printable {printable:.3f}, starts {t[:40]!r}")
s = b64[1:]
svgfrag = base64.b64decode(s[:len(s) // 4 * 4]).decode('ascii')
out.append(f"offset 1 decodes to {len(svgfrag)} ASCII characters; {len(s) % 4} Base64 characters left over at the end ({s[len(s)//4*4:]!r})")
open(R('results', 'ns7ew88_decoded.txt'), 'w').write(svgfrag)
paths = re.findall(r'\sd="([^"]*)', svgfrag)
out.append(f"paths: {len(paths)}; first path complete: {'Z"/>' in svgfrag}; second path cut after {len(paths[-1])} characters")
# minimal wrapper: the missing head had the <svg> tag and a style for .cls-1 (white fill)
wrapped = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 500 500"><defs><style>.cls-1{fill:#fff;}' +
           svgfrag + ('' if svgfrag.endswith('</svg>') else '"/></g></svg>'))
open(R('results', 'ns7ew88_reconstructed.svg'), 'w').write(wrapped)

# ---- nzl7517
t = open(R('src', 'nzl7517_body.txt')).read()
by = bytearray(); bad = []
for i, c in enumerate(t):
    try:
        by += c.encode('cp1252')
    except UnicodeEncodeError:
        bad.append((i, f"U+{ord(c):04X}")); by += b'?'
by = bytes(by)
out.append('')
out.append(f"nzl7517: {len(t)} characters; not in Windows-1252: {bad}")
out.append("bytes (Windows-1252 reading): " + by.hex(' '))
unit = 'Š|§3 H bž½hôX'
out.append(f"repeated unit {unit!r} (bytes {unit.encode('cp1252').hex(' ')}) at character positions "
           f"{[m.start() for m in re.finditer(re.escape(unit), t)]}; 'H bž½hôX' at {[m.start() for m in re.finditer(re.escape('H bž½hôX'), t)]}")
segs = re.split(re.escape(unit), t)
out.append("pieces between the repeats: " + json.dumps(segs, ensure_ascii=False))
cnt = collections.Counter(by)
H = -sum(c / len(by) * math.log2(c / len(by)) for c in cnt.values())
out.append(f"distinct byte values {len(cnt)}; spaces {cnt[32]}; bytes >= 0x80: {sum(x >= 128 for x in by)}; byte entropy {H:.2f} bits")
best = []
for k in range(256):
    x = bytes(b ^ k for b in by)
    best.append((sum(65 <= (b | 32) <= 122 or b == 32 for b in x) / len(x), k))
best.sort(reverse=True)
out.append("single-byte XOR, best letter/space share: " + ', '.join(f"0x{k:02x}:{s:.2f}" for s, k in best[:3]))
try:
    base64.b64decode(t, validate=True); out.append("valid Base64: yes")
except Exception:
    out.append("valid Base64: no (contains characters outside the Base64 alphabet)")
try:
    by.decode('utf-8'); out.append("valid UTF-8 bytes: yes")
except UnicodeDecodeError as e:
    out.append(f"valid UTF-8 bytes: no ({e.reason} at byte {e.start})")
open(R('results', 'decode_output.txt'), 'w').write('\n'.join(out) + '\n')
print('\n'.join(out))
