"""Cipher 67 (Dyslexic philosopher): three stages.

1. The crossword clues (67_directions.jpg) answer, in order, NEMESES, PENSEE, UNSEWN, NEWSLESS,
   SENSELESS, GENESES, ENSUE, ESSENCES.  Apart from the one printed letter in each grid
   (M, P, U, L, L, G, U, C) every letter is a compass direction N/E/S/W.
2. Starting at A in the digit grid (src/ct/67.txt) and stepping once per direction letter
   (48 steps; the non-direction letters are skipped) lands exactly on B.  The 47 digits
   visited, read in order, form N = 447901969672^4 (hence 'fourth-power').
   (All 8! clue orders were tried: only the printed order reaches B with a square.)
3. sqrt(N) - 200616142791693995765451 = 31644363212022133 = 0x706c6174656175,
   which as ASCII bytes is 'plateau' (the dyslexic philosopher: Plato -> plateau).
"""
import os, math
B = os.path.dirname(os.path.abspath(__file__)) + '/..'
G = [l.strip() for l in open(B + '/src/ct/67.txt') if l.strip() and not l.startswith('#')]
words = ['NEMESES', 'PENSEE', 'UNSEWN', 'NEWSLESS', 'SENSELESS', 'GENESES', 'ENSUE', 'ESSENCES']
D = {'N': (-1, 0), 'S': (1, 0), 'E': (0, 1), 'W': (0, -1)}
r, c = [(i, row.index('A')) for i, row in enumerate(G) if 'A' in row][0]
digs = []
for w in words:
    for ch in w:
        if ch in D:
            r, c = r + D[ch][0], c + D[ch][1]
            digs.append(G[r][c])
s = ''.join(digs)
assert s.endswith('B'), s
N = int(s[:-1])
q = math.isqrt(N); assert q * q == N
q2 = math.isqrt(q); assert q2 * q2 == q
x = q - 200616142791693995765451
plain = x.to_bytes((x.bit_length() + 7) // 8, 'big').decode()
out = (f'path digits N = {N}\nN = {q2}^4\nsqrt(N) = {q}\n'
       f'sqrt(N) - 200616142791693995765451 = {x} = 0x{x:x}\nASCII: {plain}\n')
print(out)
open(B + '/results/67_plain.txt', 'w').write(out)
