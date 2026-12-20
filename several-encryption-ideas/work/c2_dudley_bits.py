# Cipher 2: maximal common bit window around the 7 "Dudley" occurrences (bits only)
import os, re
base = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
c = open(os.path.join(base, 'results/c2_ciphertext.txt')).read().strip()
VAL = {}
for i, ch in enumerate('0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ'): VAL[ch] = i
vals = [1 if ch == '.' else VAL[ch] for ch in c]
bits = []; starts = []; b = '0'
for v in vals:
    starts.append(len(bits)); bits.extend(b * v); b = '1' if b == '0' else '0'
B = ''.join(bits)
occ = [m.start() for m in re.finditer(r'(?=\.4\.2\.3\.\.\.22\.\.)', c)]
bo = [starts[o] for o in occ]
# extend left
L = 0
while all(B[x - L - 1] == B[bo[0] - L - 1] for x in bo): L += 1
R = 0
while all(x + R < len(B) and B[x + R] == B[bo[0] + R] for x in bo): R += 1
print('occurrences (symbol idx)', occ, 'bit idx', bo)
print('common window: left ext', L, 'right ext', R, 'total', L + R)
print('bits:', B[bo[0] - L: bo[0]], '|', B[bo[0]: bo[0] + R])
print('pairwise right-extension (bits) after each occurrence start:')
for i in range(len(bo)):
    row = []
    for j in range(len(bo)):
        R = 0
        while bo[i] + R < len(B) and bo[j] + R < len(B) and B[bo[i] + R] == B[bo[j] + R]: R += 1
        row.append(R if i != j else -1)
    print(occ[i], row)
for x in bo: print(x, B[x - 3:x], '|', B[x:x + 22], '|', B[x + 22:x + 40])
