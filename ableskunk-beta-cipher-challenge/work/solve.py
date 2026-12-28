"""Solve Part II: the clue from Part I is JOB 18:18 -> take every 18th letter (starting with the 18th)
and shift each back 18 places.  Also scans every (step, start, shift) decimation to show the answer is unique.
Writes ../results/solution.json and ../results/significance_scan.txt"""
import sys, json
sys.path.insert(0, '/Users/doranchak/projects/github/misc-crypto-mysteries/ableskunk-beta-cipher-challenge/work')
import lm
src = open('../src/ciphertext.txt').read()
import re
P1C = re.search(r'^I\.\s*\n(.*?)\nII\.', src, re.S | re.M).group(1).strip()
C = src.split('II.')[1].strip()
P1P = 'HEISTHRUSTFROMLIGHTINTODARKNESSANDDRIVENOUTOFTHEWORLD'
p1c = ''.join(ch for ch in P1C if ch.isalpha())
key1 = {}
for c, p in zip(p1c, P1P):
    assert key1.setdefault(c, p) == p, (c, p)          # one consistent simple substitution
def caesar(s, k): return ''.join(chr((ord(x) - 65 - k) % 26 + 65) for x in s)
# the clue: chapter 18 = step, verse 18 = shift
step, start, shift = 18, 17, 18
sel = C[start::step]
plain = caesar(sel, shift)
print('Part I :', ''.join(key1[c] for c in p1c))
print('Part II:', sel, '->', plain, 'score', round(lm.score(plain), 3))
# exhaustive decimation scan (no wrap-around), best Caesar shift per decimation
rows = []
for k in range(2, 28):
    for o in range(k):
        s = C[o::k]
        if len(s) < 15: continue   # very short decimations score high by chance
        best = max((lm.score(caesar(s, sh)), sh) for sh in range(26))
        rows.append((best[0], k, o, best[1], len(s)))
rows.sort(reverse=True)
with open('../results/significance_scan.txt', 'w') as f:
    f.write('# every k-th letter of Part II starting at 0-based offset o, best Caesar shift (quadgram mean log10)\n# score  step  offset  shift  length\n')
    for r in rows[:200]: f.write(f'{r[0]:.3f}  {r[1]:3d}  {r[2]:3d}  {r[3]:2d}  {r[4]:3d}\n')
print('top of scan:', [(round(r[0], 2),) + r[1:] for r in rows[:5]], 'of', len(rows))
json.dump({'part1_plain': ''.join(key1[c] for c in p1c), 'part1_key_cipher_to_plain': dict(sorted(key1.items())),
           'part2_rule': {'step': step, 'start_1based': start + 1, 'caesar_shift_back': shift},
           'part2_selected_letters': sel, 'part2_positions_1based': list(range(start + 1, len(C) + 1, step)),
           'part2_plain': plain, 'part2_plain_spaced': 'THROUGH KNOWLEDGE YOU WIN',
           'quadgram_score': lm.score(plain), 'next_best_decimation_score': rows[1][0]},
          open('../results/solution.json', 'w'), indent=1)
