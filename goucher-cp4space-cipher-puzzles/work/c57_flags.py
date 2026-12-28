"""Cipher 57 'Inadvertent involution' (original title 'vexed' = flags) - SOLVED, password hippopotamus.

Ciphertext: 40 flags drawn with Mathematica 8 CountryData (src/wayback/57_vexed.png), identified in
src/ct/57.txt.  Three flags must be read as the Mathematica entity that owns the picture:
  #17 Romania (not Chad), #19 NewCaledonia (Mathematica gives it the French tricolour),
  #39 WestBank (Mathematica's entity for the Palestinian flag).
Method:
  * Take the initial letter of each country: CAPSAASOOOTAHMTTRPNISIUUHDOGOSPSLEITRNWP.  The letter
    counts are those of an English sentence (P x4, W x1 fit PASSWORD), so it is a transposition.
  * The transposition is a decimation: plaintext[j] = initials[9*j mod 40] (0-indexed).  Since
    9*9 = 81 = 1 (mod 40) the permutation is its own inverse - the 'inadvertent involution' of the
    title: enciphering and deciphering are the same operation.
  * Result: CONGRATULATIONS THE PASSWORD IS HIPPOPOTAMUS (password confirmed by the oracle).
Output: results/57_plain.txt
"""
import os, re
B = os.path.dirname(os.path.abspath(__file__)) + '/..'
names = []
for line in open(B + '/src/ct/57.txt'):
    if line.startswith('#') or not line.strip() or re.fullmatch(r'[A-Z]+\s*', line): continue
    # entries look like ' 1 Comoros       2 Aruba ...' : number followed by a (possibly multi-word) name
    for num, name in re.findall(r'(\d+) ([A-Za-z][A-Za-z ]*?)(?=\s+\d+ |\s*$)', line.rstrip()):
        names.append((int(num), name.strip()))
names.sort()
assert [n for n, _ in names] == list(range(1, 41)), names
ct = ''.join(name[0].upper() for _, name in names)
print('initials:', ct)
pt = ''.join(ct[(9 * j) % 40] for j in range(40))
inv = [(9 * j) % 40 for j in range(40)]
print('decimation by 9 mod 40 is an involution:', all(inv[inv[j]] == j for j in range(40)))
print('plaintext:', pt)
assert ''.join(ct[(9 * j) % 40] for j in range(40)) == pt and ''.join(pt[(9 * j) % 40] for j in range(40)) == ct
open(B + '/results/57_plain.txt', 'w').write(
    'Cipher 57: initials of the 40 countries (CountryData names; 17 Romania, 19 NewCaledonia, 39 WestBank)\n'
    '%s\nread with decimation 9 (position 9j mod 40; 9*9 = 1 mod 40, so the cipher is an involution):\n%s\n\n'
    'CONGRATULATIONS THE PASSWORD IS HIPPOPOTAMUS\n\nPassword: hippopotamus\n' % (ct, pt))
