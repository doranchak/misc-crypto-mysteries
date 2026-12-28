"""Scores for the alternatives tried before the substitution solve (printable-ASCII fraction of the Base32-decoded bytes)
and the column-bit test that showed the digits 2-6 keep their standard Base32 values.
Usage: python3.11 -I deadends.py > ../results/deadends.txt
"""
import base64, itertools, json
S = 'tLICO43XKtIU63VJMAIUA5NUKZECKtbPKZIBUtbKLTDCAANFUYES2ZNMLHIC443MMTFGGtbFLTFBO4FUUXXCbZNFMTZbYF3ML5FbYDVJKPGGYDVJKPGGYOVLMDCSAANKKLCSbZZPUXTS62VXLAIUbZVXLEIU2ANGKHEC4tbTKPECCtbFLTFBO4FU'
def pf(t):
    b = base64.b32decode(t.upper()); return sum(32 <= x < 127 for x in b) / len(b)
def rot(s, n): return ''.join(chr((ord(c) - 65 + n) % 26 + 65) if c.isupper() else chr((ord(c) - 97 + n) % 26 + 97) if c.islower() else c for c in s)
rows = []
rows.append(('As-is (t,b read as T,B)', pf(S)))
best = max(((pf(rot(S, n)), n) for n in range(1, 26)))
rows.append(('Best Caesar shift on letters (ROT%d)' % best[1], best[0]))
atb = ''.join(chr(155 - ord(c)) if c.isupper() else chr(219 - ord(c)) if c.islower() else c for c in S)
rows.append(('Atbash (A<->Z) on letters', pf(atb)))
rows.append(('Reversed string', pf(S[::-1])))
# t,b replaced by each pair of the absent Q,R,W,7 and read as standard Base32
bestp = max(((pf(S.replace('t', a).replace('b', b)), a + b) for a, b in itertools.permutations('QRW7', 2)))
rows.append(('t,b := two of the absent Q,R,W,7 (best %s)' % bestp[1], bestp[0]))
for name, v in rows: print('%-48s printable %.2f' % (name, v))
# column test: Base32 of 7-bit ASCII forces some bits to 0 in columns 0,1,3,4,6 of every 8-char group
need = {0: lambda v: v < 16, 1: lambda v: (v >> 1) & 1 == 0, 3: lambda v: (v >> 3) & 1 == 0, 4: lambda v: v & 1 == 0, 6: lambda v: (v >> 2) & 1 == 0}
print('digit occurrences in constrained columns (standard values 2=26 .. 7=31):')
for i, c in enumerate(S):
    if c.isdigit() and i % 8 in need:
        v = 26 + int(c) - 2
        print('  pos', i, 'col', i % 8, 'digit', c, 'value', v, 'ok' if need[i % 8](v) else 'VIOLATES')
