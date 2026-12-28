"""Cipher 61 'Discrepancy': the 1160 bits are XORed with the length-1160 discrepancy-2 sequence
of Konev & Lisitsa (arXiv:1402.2184, Feb 2014; '+' = 1, '-' = 0). Result is 145 bytes of Latin-1 text."""
import os
B = os.path.dirname(os.path.abspath(__file__)) + '/..'
bits = open(B + '/src/ct/61.txt').read().strip()
seq = [l for l in open(B + '/src/ref/konev_lisitsa_1160.txt') if not l.startswith('#')][0].strip()
assert len(bits) == len(seq) == 1160
v = [1 if c == '+' else -1 for c in seq]   # check the discrepancy really is 2
d = max(abs(sum(v[i - 1] for i in range(k, j + 1, k))) for k in range(1, 1161) for j in range(k, 1161, k))
x = ''.join(str(int(a) ^ (c == '+')) for a, c in zip(bits, seq))
pt = bytes(int(x[i:i + 8], 2) for i in range(0, 1160, 8)).decode('latin-1')
print('discrepancy', d); print(pt)
open(B + '/results/61_plain.txt', 'w').write(pt + '\n')
