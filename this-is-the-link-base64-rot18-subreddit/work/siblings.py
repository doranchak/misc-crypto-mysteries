#!/usr/bin/env python3
"""Decode the other small puzzles u/23022022 posted on 23-24 Feb 2022 (and the
reply puzzle u/Im_Zayk posted in r/Cipher the same night).

    python3 -I work/siblings.py   ->  results/siblings.txt, results/siblings.json
"""
import base64
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)


def shift(s, k):
    o = []
    for c in s:
        if c.isupper():
            o.append(chr((ord(c) - 65 + k) % 26 + 65))
        elif c.islower():
            o.append(chr((ord(c) - 97 + k) % 26 + 97))
        else:
            o.append(c)
    return ''.join(o)


def vigenere(s, key, sign):
    """sign=+1 encrypt (C=P+K), -1 decrypt; key advances on letters only (cryptii default)."""
    o, i = [], 0
    for c in s:
        if c.isalpha():
            b = 65 if c.isupper() else 97
            o.append(chr((ord(c) - b + sign * (ord(key[i % len(key)].lower()) - 97)) % 26 + b))
            i += 1
        else:
            o.append(c)
    return ''.join(o)


rows = []


def add(where, cipher, method, plain, solver, expect):
    ok = plain == expect
    rows.append({'where': where, 'cipher': cipher, 'method': method, 'plain': plain,
                 'solver': solver, 'matches_public_answer': ok})
    assert ok, (where, plain, expect)


add('u/23022022 profile post szaqvk, title "4"', 'lipps', 'Caesar, shift back 4 (title = shift)',
    shift('lipps', -4), 'self-evident (no comments)', 'hello')
add('u/23022022 profile post szart4, title "8"', 'pwe izm gwc', 'Caesar, shift back 8 (title = shift)',
    shift('pwe izm gwc', -8), 'self-evident (no comments)', 'how are you')
add('r/Cipher szb2lo, title "6"', 'byffi', 'Caesar, shift FORWARD 6 (OP: "6 is shift 6"; the text was made by shifting hello back 6)',
    shift('byffi', 6), 'u/JasonStrode (replied "muuj suxtotm" = "good morning" +6); OP confirmed "hello"', 'hello')
b = shift('V2qbfLAdVsOai3Sqhl==', -5)
add('r/CipherBrowser szcmkz "Combination of Caesar Cipher and Base64"', 'V2qbfLAdVsOai3Sqhl==  (hint "a to f")',
    'Caesar shift back 5 on letters -> ' + b + ' -> Base64', base64.b64decode(b).decode(),
    'u/JasonStrode', 'CipherBrowser')
b32 = base64.b32decode('JNVCAYLEMZ2WG4D2OJXCAYLJMRTSA4RAOBVGK3J7').decode()
add('r/CipherBrowser szwwfp "Base32 and Vigenère"', 'JNVCAYLEMZ2WG4D2OJXCAYLJMRTSA4RAOBVGK3J7',
    'Base32 -> "' + b32 + '" -> Vigenère decrypt, key CRYPTII', vigenere(b32, 'cryptii', -1),
    'u/NickSB2013', 'Is community have a rule?')
add('r/Cipher szxzyr "This is the link" (this report)', 'r/NjUgNjEgNzggNjAgNjcgNzAgNCA3IDYgNzggNzAgNjEgOCAzIDYgNjc=',
    'Base64 -> ROT18 (digits ROT5) -> A1Z26 -> Caesar back 7', 'cipherbutprivate',
    'u/EZice (deleted comment, recovered from the Wayback Machine); u/Im_Zayk joined the subreddit', 'cipherbutprivate')
add('r/Cipher szxzyr, OP comment hybb0mz', 'KljyfwaJpwoly', 'Caesar shift back 7', shift('KljyfwaJpwoly', -7),
    'u/Im_Zayk ("DECRYPTCIPHER")', 'DecryptCipher')
add('r/Cipher t05l9d "Vegenère"', 'www.reddit.com/r/BnecfhlArrslj',
    'Vigenère ENcrypt with key CRYPTII (i.e. the post was made with the decrypt button)',
    vigenere('BnecfhlArrslj', 'cryptii', +1), 'u/EZice guessed r/DecryptCipher without decrypting (deleted comment, Wayback); key CRYPTII as in szwwfp (u/NickSB2013)',
    'DecryptCipher')

# u/Im_Zayk's reply puzzle t02m2i "Solve." (A-E -> 3 letters, F-J/P-T/U-Z -> 1, K-O -> 2)
KEY = {'A': 'EJO', 'B': 'FKP', 'C': 'GLQ', 'D': 'MIR', 'E': 'INS',
       'F': 'E', 'G': 'D', 'H': 'C', 'I': 'B', 'J': 'A',
       'K': 'QP', 'L': 'SR', 'M': 'UT', 'N': 'WV', 'O': 'YX',
       'P': 'Z', 'Q': 'Y', 'R': 'X', 'S': 'W', 'T': 'V',
       'U': 'J', 'V': 'K', 'W': 'L', 'X': 'M', 'Y': 'N', 'Z': 'O'}
ATTESTED = set('ACDEGHILMNOPRSTUVY')       # letters that occur in the message
CT = 'VCBW BW EJO GLQXNZVBGLQ UTINSWWEJODINS, EJOWVMIR NYXJ CEJOKINS WYXSRKINSMIR BV.'
PT = 'THIS IS A CRYPTIC MESSAGE, AND YOU HAVE SOLVED IT.'


def zenc(p):
    return ''.join(KEY.get(c, c) for c in p)


assert zenc(PT) == CT, zenc(PT)
rows.append({'where': 'r/Cipher t02m2i "Solve." by u/Im_Zayk (reply puzzle, not by OP)', 'cipher': CT,
             'method': 'monoalphabetic substitution onto 1-3 letter codes (A-E: 3 letters, F-J: 1, K-O: 2, P-T: 1, U-Z: 1)',
             'plain': PT, 'solver': 'no correct public answer in the thread (OP\'s quipqiup attempt failed); solved here',
             'matches_public_answer': None})

with open(os.path.join(ROOT, 'results', 'siblings.txt'), 'w') as f:
    for r in rows:
        f.write('%s\n  cipher : %s\n  method : %s\n  plain  : %s\n  solver : %s\n\n' %
                (r['where'], r['cipher'], r['method'], r['plain'], r['solver']))
    f.write("Im_Zayk key (plaintext -> code), letters marked * are inferred from the pattern, not attested:\n")
    for k in sorted(KEY):
        f.write('  %s -> %s%s\n' % (k, KEY[k], '' if k in ATTESTED else ' *'))
    f.write('  pattern: A-E -> x+4,x+9,x+14 (except D, written MIR, expected HMR); F-J -> E..A reversed;\n'
            '           K-O -> (2x-4, 2x-5) with A=0; P-T -> Z..V reversed; U-Z -> x-11\n')
    f.write('  re-encrypting the plaintext reproduces the ciphertext exactly: %s\n' % (zenc(PT) == CT))
json.dump({'rows': rows, 'im_zayk_key': KEY, 'attested': sorted(ATTESTED)},
          open(os.path.join(ROOT, 'results', 'siblings.json'), 'w'), indent=1, ensure_ascii=False)
for r in rows:
    print(r['where'], '->', r['plain'])
