"""Decode the 5-bit text table of the CSB (Atari ST) starting game (csbgame2.dat == mini.dat region).
Each big-endian 16-bit word holds three 5-bit codes: 0-25 = A-Z, 26 = space, 27 = '.',
28 = line break, 30 = escape (next code 0..3 -> '?', '!', 'THE ', 'YOU '), 31 = end of string.
Strings start on a word boundary. The table runs from offset 14894 to 15560 in this file.
Usage: dump_texts.py csbgame2.dat out.json"""
import struct, sys, json
b = open(sys.argv[1], 'rb').read()
START, END = 14894, 15560
ESC = {0: '?', 1: '!', 2: 'THE ', 3: 'YOU '}
def decode(off):
    s, raw, i, esc = '', [], 0, False
    while True:
        w = struct.unpack('>H', b[off + 2*i:off + 2*i + 2])[0]; raw.append(w); i += 1
        for c in ((w >> 10) & 31, (w >> 5) & 31, w & 31):
            if esc: s += ESC.get(c, '{%d}' % c); esc = False; continue
            if c == 31: return s, raw, i
            if c == 30: esc = True; continue
            s += chr(65 + c) if c < 26 else {26: ' ', 27: '.', 28: '/', 29: '{29}'}[c]
texts, o = [], START
while o < END:
    s, raw, n = decode(o)
    texts.append({'offset': o, 'text': s, 'words': ['%04X' % w for w in raw]}); o += 2 * n
for t in texts: print(t['offset'], t['text'])
json.dump(texts, open(sys.argv[2], 'w'), indent=1)
