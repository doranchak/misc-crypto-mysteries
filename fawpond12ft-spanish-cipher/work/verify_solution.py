"""Reproduce the solution: Enigma I, rotors I-II-III, UKW B, rings AAA, start BLI, plugboard AM ER OT.
Also shows that the two posted O's at letters 11 and 83 must be Q (no plug explains them)."""
import itertools, sys
A = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ'
ROT = {'I': ('EKMFLGDQVZNTOWYHXUSPAIBRCJ', 'Q'), 'II': ('AJDKSIRUXBLHWTMCQGZNPYFVOE', 'E'),
       'III': ('BDFHJLCPRTXVZNYEIWGAKMUSQO', 'V')}
UKW_B = 'YRUHQSLDPXNGOKMIEBFZCWVJAT'

def enigma(text, rotors=('I', 'II', 'III'), start='BLI', rings='AAA', plugs='AM ER OT'):
    pb = {c: c for c in A}
    for p in plugs.split():
        pb[p[0]], pb[p[1]] = p[1], p[0]
    W = [ROT[r][0] for r in rotors]; N = [ROT[r][1] for r in rotors]
    pos = [A.index(c) for c in start]; rg = [A.index(c) for c in rings]
    out = []
    for ch in text:
        if A[pos[1]] in N[1]: pos[0] = (pos[0] + 1) % 26; pos[1] = (pos[1] + 1) % 26
        elif A[pos[2]] in N[2]: pos[1] = (pos[1] + 1) % 26
        pos[2] = (pos[2] + 1) % 26
        x = A.index(pb[ch])
        for i in (2, 1, 0):
            s = (pos[i] - rg[i]) % 26; x = (A.index(W[i][(x + s) % 26]) - s) % 26
        x = A.index(UKW_B[x])
        for i in (0, 1, 2):
            s = (pos[i] - rg[i]) % 26; x = (W[i].index(A[(x + s) % 26]) - s) % 26
        out.append(pb[A[x]])
    return ''.join(out)

assert enigma('AAAAA', start='AAA', plugs='') == 'BDZGO'
assert enigma('AAAAA', start='AAA', rings='BBB', plugs='') == 'EWTYX'
posted = ('IUVZH DCFRN OCMTL XALJM DBOMO VLRTJ JYMCQ DUJUC ZNLFS FGBFY CUXKF JSRHJ ZMXIZ JSYOQ UBBRY HWIAK '
          'VDOYB FGADS APYEG ITHZA JGGHC RKVDR WCMAF CHWHP ESW').replace(' ', '')
fixed = posted[:10] + 'Q' + posted[11:82] + 'Q' + posted[83:]
print('as posted :', enigma(posted))
print('corrected :', enigma(fixed))
assert enigma(enigma(fixed)) == fixed
print('O positions (1-based):', [i + 1 for i, c in enumerate(posted) if c == 'O'])
for pos, want in ((10, 'H'), (82, 'L')):
    fits = [L for L in A if enigma(posted[:pos] + L + posted[pos + 1:])[pos] == want]
    print(f'letter {pos + 1}: posted {posted[pos]}, ciphertext letter that gives {want}: {fits}')
# no 4th cable is possible: every letter occurs in the ciphertext, so any extra pair changes the plaintext
base = enigma(fixed)
changed = min(sum(a != b for a, b in zip(enigma(fixed, plugs='AM ER OT ' + x + y), base))
              for x, y in itertools.combinations('BCDFGHIJKLNPQSUVWXYZ', 2))
print('fewest plaintext letters changed by any extra cable:', changed)
