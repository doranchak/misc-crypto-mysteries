"""Cipher 24 'ADFGVX' (2013-04-09): SOLVED, key CAMBRIDGE, password cantabrigia.

How it was broken (no keyword guessing needed):
1. The ciphertext letter distribution depends strongly on position mod 18 (G-test z ~ 15):
   exactly 9 residues mod 18 almost never contain F (2 of 414 letters) and the other 9 rarely
   contain G. These are the two ADFGVX coordinate classes (square row / square column), and
   residue r and r+9 always belong to opposite classes. So the 'transposition' has period 9:
   the fractionated text F was written in rows of 9, the 9 columns were reordered by the key
   and the result was read off row by row again (not column by column).  So
   ct[9i + c] = F[9i + order[c]] (order = alphabetical column order of the key).
2. Within 18-blocks, the most strongly dependent residue pairs (G-statistic) form a perfect
   row/column matching; with the period-9 row parity they chain into one 9-cycle, giving
   order = [1,3,0,6,8,7,5,2,4] = the alphabetical order of C,A,M,B,R,I,D,G,E.
3. Undoing it gives 414 ordered pairs with only 26 distinct values and pair IoC 2.22 (English);
   a simple-substitution hill-climb reads the text, and the solved square is the keyword square
   CAMBRIDGE + 0-9 + the remaining letters, i.e. the same key for both stages, as the post says.
The script recovers the column order from the statistics, checks it against CAMBRIDGE, and
decrypts with the keyword square.
"""
import os, itertools
import numpy as np
B = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ct = open(os.path.join(B, 'src/ct/24.txt')).read().strip()
assert len(ct) == 828 and set(ct) <= set('ADFGVX')
L = 'ADFGVX'
a = np.array([L.index(c) for c in ct])

# --- 1. two coordinate classes with period 18 -------------------------------------------
cntF = [int((a[r::18] == 2).sum()) for r in range(18)]
cls = [1 if f > 3 else 0 for f in cntF]            # 1 = residue that can hold F
print('F count by position mod 18:', cntF)
assert all(cls[r] != cls[r + 9] for r in range(9))  # period-9 structure with row parity

# --- 2. recover the column order from dependent residue pairs ---------------------------
def G(x, y):
    h = np.zeros((6, 6)); np.add.at(h, (x, y), 1); h += 1e-9
    e = h.sum(1, keepdims=True) * h.sum(0, keepdims=True) / h.sum()
    return 2 * (h * np.log(h / e)).sum()
blk = a.reshape(-1, 18)
pairs = sorted(((G(blk[:, r], blk[:, s]), r, s) for r in range(18) for s in range(r + 1, 18)
                if cls[r] != cls[s]), reverse=True)
match, used = [], set()
for g, r, s in pairs:                                   # greedy row/column matching
    if r not in used and s not in used:
        match.append((r, s)); used |= {r, s}
# chain: residues 0-8 = even row of an 18-block, 9-17 = odd row.  In an even row F offsets
# (0,1),(2,3),(4,5),(6,7) are letter pairs and offset 8 pairs with offset 0 of the odd row;
# in an odd row offsets (1,2),(3,4),(5,6),(7,8) pair.  Walk the chain from the cross-row pair.
nb = {}
for r, s in match: nb[r] = s; nb[s] = r
cross = [(r, s) for r, s in match if (r < 9) != (s < 9)][0]
even8, odd0 = (cross if cross[0] < 9 else cross[::-1])
inv = [None] * 9                                      # inv[m] = ct column holding F offset m
inv[8], inv[0] = even8, odd0 - 9
for m in range(0, 8):
    if m % 2 == 0: inv[m + 1] = nb[inv[m]]            # even-row pair (m, m+1)
    else: inv[m + 1] = nb[inv[m] + 9] - 9             # odd-row pair (m, m+1)
order = [None] * 9
for m, c in enumerate(inv): order[c] = m
key = 'CAMBRIDGE'
key_order = sorted(range(9), key=lambda i: key[i])
print('recovered order:', order, ' alphabetical order of CAMBRIDGE:', key_order)
assert order == key_order

# --- 3. decrypt with the keyword square --------------------------------------------------
F = ''.join(ct[9 * i + c] for i in range(len(ct) // 9)
            for c in [key_order.index(m) for m in range(9)])
alpha = ''.join(dict.fromkeys(key + '0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ'))
square = {L[i // 6] + L[i % 6]: alpha[i] for i in range(36)}
plain = ''.join(square[F[2 * k:2 * k + 2]] for k in range(len(F) // 2))
print('square rows:', ' '.join(alpha[i:i + 6] for i in range(0, 36, 6)))
print(plain)
nice = ('WELL DONE, YOU HAVE SUCCESSFULLY DECIPHERED THE ADFGVX CIPHER, WHICH WAS USED BY THE GERMAN '
        'ARMY DURING THE FIRST WORLD WAR TO ENCRYPT MESSAGES AND BELIEVED TO BE UNBREAKABLE. THE FIRST '
        'STAGE IS A SUBSTITUTION WHICH USES A POLYBIUS SQUARE TO SPLIT EACH OF THE 36 POSSIBLE CHARACTERS '
        'INTO AN ORDERED PAIR FROM THE ALPHABET ADFGVX. THIS IS FOLLOWED BY A TRANSPOSITION WHERE THE NEW '
        'CHARACTERS ARE WRITTEN IN COLUMNS WHICH ARE THEN REORDERED ACCORDING TO THE SAME KEY AS BEFORE. '
        'THE PASSWORD IS CANTABRIGIA')
assert ''.join(c for c in nice if c.isalnum()) == plain
open(os.path.join(B, 'results/24_plain.txt'), 'w').write(
    plain + '\n\n' + nice + '\n\nKey (transposition and square): CAMBRIDGE\n'
    'Square (rows/cols ADFGVX): ' + ' '.join(alpha[i:i + 6] for i in range(0, 36, 6)) + '\n'
    'Transposition: rows of 9, columns reordered by the key order, read row by row.\n'
    'Password: cantabrigia\n')
