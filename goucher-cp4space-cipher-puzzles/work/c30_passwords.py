"""Cipher 30 'Finale' (2013-05-21), last cipher of Season I.

Each token <letter><n> means: the n-th letter of the password of cipher
(letter index + 5), i.e. A = cipher 5, B = cipher 6, ..., Y = cipher 29 and
Z = cipher 30 itself.  With the Season I passwords known so far, the partial
decryption reads unambiguously as
  CONGRATULATIONS FOR DECRYPTING THE THIRTIETH CIPHER. THIS REQUIRES KNOWLEDGE OF
  THE PREVIOUS PASSWORDS, GIVING A POSITIVE FEEDBACK EFFECT. CONSEQUENTLY IT
  SHOULD BE POSSIBLE FOR YOU TO REVERSE ENGINEER THIS TO OBTAIN EARLIER PASSWORDS
and, as the plaintext says, it can be inverted: the Z tokens (cipher 30 itself)
spell APOTHEOSIS (oracle OK), and the letters of still-unknown passwords are
recovered (printed below).
"""
import os, re, json
from collections import defaultdict
B = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
pw = {4: 'cdtsrjnhr', 5: 'limprook', 7: 'pierre', 9: 'saturnalia', 10: 'edfredkin',
      11: 'babbage', 14: 'cubefree', 15: 'sevenspades', 16: 'tortuous', 17: 'cannelloni',
      18: 'ramanujan', 19: 'confidential', 20: 'archimedes', 21: 'farida', 22: 'wyverns',
      25: 'copernicium', 26: 'vacuous', 28: 'goldensyrup', 29: 'sesquioxidizing'}
toks = [(ord(l) - 65 + 5, int(n)) for l, n in re.findall(r'([A-Z])(\d+)', open(os.path.join(B, 'src/ct/30.txt')).read())]
partial = ''.join(pw[c][n - 1] if c in pw else '?' for c, n in toks)
print(partial)
plain = ('congratulationsfordecryptingthethirtiethcipherthisrequiresknowledgeofthepreviouspasswords'
         'givingapositivefeedbackeffectconsequentlyitshouldbepossibleforyoutoreverseengineerthis'
         'toobtainearlierpasswords')
assert len(plain) == len(toks)
assert all(a == '?' or a == b for a, b in zip(partial, plain))
rec = defaultdict(dict)
for (c, n), ch in zip(toks, plain):
    if c not in pw: rec[c][n] = ch
lines = []
for c in sorted(rec):
    s = ''.join(rec[c].get(k, '_') for k in range(1, max(rec[c]) + 1))
    lines.append('cipher %d password letters: %s' % (c, s)); print(lines[-1])
open(os.path.join(B, 'results/30_plain.txt'), 'w').write(
    plain.upper() + '\n\nCONGRATULATIONS FOR DECRYPTING THE THIRTIETH CIPHER. THIS REQUIRES KNOWLEDGE OF THE PREVIOUS\n'
    'PASSWORDS, GIVING A POSITIVE FEEDBACK EFFECT. CONSEQUENTLY IT SHOULD BE POSSIBLE FOR YOU TO REVERSE\n'
    'ENGINEER THIS TO OBTAIN EARLIER PASSWORDS.\n\nPassword (Z tokens = cipher 30): apotheosis\n' + '\n'.join(lines) + '\n')
