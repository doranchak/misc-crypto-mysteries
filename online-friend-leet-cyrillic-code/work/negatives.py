#!/usr/bin/env python3
"""Readings tried in the thread (or obvious alternatives) and why they fail.

Run:  python3 -I work/negatives.py src/post_hgsa8t.json
Prints only Unicode block names / counts, not raw junk strings.
"""
import base64
import binascii
import json
import sys
import unicodedata

LEET = {'o': '0', 'i': '1', '2': '2', 'e': '3', 'a': '4',
        's': '5', 'g': '6', 't': '7', '8': '8', '9': '9'}


def block(cp):
    if 0x0400 <= cp <= 0x04FF:
        return 'Cyrillic'
    if 0x1000 <= cp <= 0x109F:
        return 'Myanmar'
    if 0x4E00 <= cp <= 0x9FFF or 0x3400 <= cp <= 0x4DBF:
        return 'CJK'
    if cp < 0x80:
        return 'ASCII'
    return 'other'


post = json.load(open(sys.argv[1]))['data'][0]
ct = post['selftext'].split('\n')[0].strip()
toks = ct.split()
digits = [''.join(LEET[c] for c in t) for t in toks]

# 1. same digits read as hexadecimal code points (u/pwandz's idea, with t=7)
hexcps = [int(d, 16) for d in digits]
from collections import Counter
print('hex reading: blocks', Counter(block(c) for c in hexcps))
print('  e2 -> 0x32 =', repr(chr(0x32)), '(a digit, not a space) ; letter names:',
      sorted({unicodedata.name(chr(c), '?').split(' LETTER')[0] for c in hexcps if c != 0x32}))

# 2. decimal reading (the solution) for comparison
dec = [int(d) for d in digits]
print('decimal reading: blocks', Counter(block(c) for c in dec))

# 3. hex string packed into UTF-16 (what u/pwandz posted as CJK)
#    -> needs 108G etc.; G is not a hex digit, so it only works after changing letters.
print('non-hex symbols in the leet layer:', sorted(set(''.join(toks)) - set('0123456789abcdef')))

# 4. base64 of the raw string without spaces (u/Tamramsy's first try)
raw = ''.join(toks)
pad = raw + '=' * (-len(raw) % 4)
b = base64.b64decode(pad)
try:
    b.decode('utf-8')
    print('base64: valid UTF-8 (unexpected)')
except UnicodeDecodeError:
    print('base64: %d bytes, not valid UTF-8; printable ASCII share %.2f'
          % (len(b), sum(32 <= x < 127 for x in b) / len(b)))
