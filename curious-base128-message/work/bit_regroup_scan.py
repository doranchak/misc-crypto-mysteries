"""Scan that found the answer: map every posted character to a 7-bit number under two
candidate alphabets, concatenate the 7-bit groups (MSB-first or LSB-first), re-cut the
bit stream into 8-bit bytes at every offset 0..7 and count printable ASCII bytes.
  A: value = code point, except U+0100..U+011F -> 0..31 (control codes moved up by 256)
  B: alphabet = ' '..'~' (0..94) followed by U+0100.. (95..)
Usage: python3 -I bit_regroup_scan.py ../src/reddit-post-arctic-shift.json
"""
import json, re, sys
s = json.load(open(sys.argv[1]))['data'][0]['selftext']
r = re.sub(r'\\(.)', r'\1', s)                     # undo Reddit markdown escapes
def mapA(c):
    o = ord(c); return o - 0x100 if o >= 0x100 else o
def mapB(c):
    o = ord(c); return o - 0x20 if o < 0x100 else o - 0x100 + 95
print('map order offset printable/bytes  first 12 bytes (hex)')
for name, m in (('A', mapA), ('B', mapB)):
    v = [m(c) for c in r]
    for order in ('msb', 'lsb'):
        bits = ''.join(format(x, '07b') if order == 'msb' else format(x, '07b')[::-1] for x in v)
        for off in range(8):
            by = bytes(int(bits[i:i+8] if order == 'msb' else bits[i:i+8][::-1], 2)
                       for i in range(off, len(bits) - 7, 8))
            pr = sum(1 for x in by if 32 <= x < 127)
            print(f'{name}   {order}   {off}      {pr:3d}/{len(by)}        {by[:12].hex()}')
