"""Cipher 62 ("Also untitled"): ciphertext autokey + reversal.

The title points back to Cipher 32 ("Untitled"), which was block reversal plus a
ciphertext-autokey Vigenere.  Cipher 62 uses the same two "relatively simple ideas"
on the 26-letter alphabet (A=0):

    encrypt:  s_0 = p_0,  s_i = s_{i-1} + p_i  (mod 26)   (running sum = ciphertext autokey, lag 1)
              ciphertext = reverse(s)
    decrypt:  s = reverse(ciphertext);  p_0 = s_0,  p_i = s_i - s_{i-1}  (mod 26)

The 54-letter ciphertext gives CONGRATULATIONS FOR DECIPHERING THIS THE PASSWORD IS
EMPTYSET (password confirmed against the solvers' page, 2026-12-26).  Nobody had
solved it in 2014: the honor roll still says "Unsolved as of yet".
"""
import os
B = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ct = open(os.path.join(B, 'src/ct/62.txt')).read().strip()
s = [ord(x) - 65 for x in reversed(ct)]
p = [s[0]] + [(s[i] - s[i - 1]) % 26 for i in range(1, len(s))]
plain = ''.join(chr(65 + x) for x in p)
assert plain == 'CONGRATULATIONSFORDECIPHERINGTHISTHEPASSWORDISEMPTYSET', plain
# re-encrypt to check the construction
acc, enc = 0, []
for x in p:
    acc = (acc + x) % 26
    enc.append(chr(65 + acc))
assert ''.join(reversed(enc)) == ct
open(os.path.join(B, 'results/62_plain.txt'), 'w').write(
    'CONGRATULATIONS FOR DECIPHERING THIS THE PASSWORD IS EMPTYSET\n')
print(plain)
