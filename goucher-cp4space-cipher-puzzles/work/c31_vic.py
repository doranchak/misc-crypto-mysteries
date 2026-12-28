"""Cipher 31 'Polyphasic' (2013-06-11): straddling checkerboard + 8-digit Vigenere (VIC-style).

1. All repeated digit runs in the ciphertext lie at distances that are multiples of 8, and
   each of the 8 phases has one strongly dominant digit: a periodic additive key mod 10.
   Taking the dominant digit of each phase as plaintext digit 0 gives the key 57885161.
2. The de-keyed digit stream is a straddling checkerboard with row digits 0 and 9; the
   frequent '00' is the space and 7 06 2 = THE.  Reading 'THIS CIPHER USES A STRADDLING
   CHECKERBOARD' fixes the board, whose top row (1-8) is the keyword SENORITA:
        1 2 3 4 5 6 7 8          row 0: 0=space B C D F G H J K L
        S E N O R I T A          row 9: M P Q U V W X Y Z .
Plaintext ends: THE PASSWORD FOR THE SOLVERS AREA IS THE KEY TO THE STRADDLING
CHECKERBOARD STEP WHICH IS SENORITA.  (oracle OK)
"""
import os, re
from collections import Counter
B = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
s = ''.join(re.findall(r'\d', open(os.path.join(B, 'src/ct/31.txt')).read()))
key = [int(Counter(s[p::8]).most_common(1)[0][0]) for p in range(8)]
print('Vigenere key (mod 10):', ''.join(map(str, key)))
d = ''.join(str((int(c) - key[i % 8]) % 10) for i, c in enumerate(s))
board = {str(i + 1): ch for i, ch in enumerate('SENORITA')}
board.update({'0' + str(i): ch for i, ch in enumerate(' BCDFGHJKL')})
board.update({'9' + str(i): ch for i, ch in enumerate('MPQUVWXYZ.')})
out = []; i = 0
while i < len(d):
    t = d[i:i + 2] if d[i] in '09' else d[i]
    out.append(board.get(t, '?')); i += len(t)
pt = ''.join(out)
print(pt)
open(os.path.join(B, 'results/31_plain.txt'), 'w').write(
    'Vigenere key: %s; checkerboard keyword SENORITA (rows 0 and 9)\n\n%s\n' % (''.join(map(str, key)), pt))
