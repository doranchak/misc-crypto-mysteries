"""Cipher 11 'Musical mayhem' (2013-01-08).

The post's audio link (docs.google.com/open?id=0B7zc3Wqisi4jMnRiWGNuRGxpdUk) now
needs a sign-in because of Google's 2021 resource-key change. The Wayback
Machine's 2021 capture of drive.google.com/file/d/<id>/view gives the file name
(mus2.mid) and its resourceKey (0-0KoJOIjZcbnlq6sD3x8thg); with
...&resourcekey=... the 121-byte MIDI downloads again (src/wayback/11_mus2.mid).
Its 14 notes are D E F A C E D . C A B B A G E = 'DEFACED CABBAGE' (the preview
image shows the same notes reordered, CAGED ABBED FACE, as a pitch reference).
Variant-Beaufort ('inverse Vigenere', p = c + k) with key DEFACEDCABBAGE gives
CONGRATULATIONS FOR SOLVING THIS INVERSE VIGENERE CIPHER THE PASSWORD IS BABBAGE
"""
import os, sys
B = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(B, 'work'))
from lib import clean, vig_dec

d = open(os.path.join(B, 'src/wayback/11_mus2.mid'), 'rb').read()
names = ['C', 'C#', 'D', 'D#', 'E', 'F', 'F#', 'G', 'G#', 'A', 'A#', 'B']
i = d.find(b'MTrk') + 8; run = None; notes = []
def vlq(i):
    v = 0
    while True:
        b = d[i]; i += 1; v = (v << 7) | (b & 127)
        if b < 128: return v, i
while i < len(d):
    dt, i = vlq(i)
    if d[i] == 0xff:
        ln, j = vlq(i + 2); i = j + ln; continue
    if d[i] >= 0x80: run = d[i]; i += 1
    if run & 0xf0 in (0x80, 0x90, 0xa0, 0xb0, 0xe0):
        n, v = d[i], d[i + 1]; i += 2
        if run & 0xf0 == 0x90 and v: notes.append(names[n % 12])
    else:
        i += 1
key = ''.join(notes)
print('MIDI notes:', ' '.join(notes), '->', key)
ct = clean(open(os.path.join(B, 'src/ct/11.txt')).read())
pt = vig_dec(ct, key, 'var')
print(pt)
open(os.path.join(B, 'results/11_plain.txt'), 'w').write(
    'key (MIDI notes): %s\n%s\n\nCONGRATULATIONS FOR SOLVING THIS INVERSE VIGENERE CIPHER. THE PASSWORD IS BABBAGE\n' % (key, pt))
