"""Challenge 8: Blowfish, then Dvorak, then pairs reversed, then alternate characters.

Run: /opt/homebrew/bin/python3.11 -I work/ch08_blowfish.py
Layers (each ends in a clue for the next one):
  1. The 927 digits are 3-digit ASCII codes.  CLUE:TERMIALS -> the characters at the termial
     (triangular-number) positions 1, 3, 6, 10, ... spell "clue:hsifwolb-puzzle..."; the other
     272 characters are hex.
  2. "hsifwolb" is "blowfish" backwards: reverse the 272-character hex string and decrypt it with
     Blowfish (ECB) under the key "puzzle".  PKCS#7 padding (02 02).  Ends in <CLUE:DVORAK>.
  3. Read every character by its place on a Dvorak keyboard as the QWERTY character at the same
     place.  Ends in [CLUE:EFCDAB].
  4. EFCDAB = ABCDEF with its pairs in reverse order: reverse the text in 2-character units.
     Ends in plain (CLUE:ALT).
  5. ALT = alternate characters: the even ones give the question, the odd ones the answer sentence.
No third-party package is needed: Blowfish comes from work/blowfish.py."""


import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from blowfish import Blowfish          # pure-Python Blowfish, tables built from the digits of pi


QWERTY = '`1234567890-=qwertyuiop[]\\asdfghjkl;\'zxcvbnm,./' + '~!@#$%^&*()_+QWERTYUIOP{}|ASDFGHJKL:"ZXCVBNM<>?'
DVORAK = '`1234567890[]\',.pyfgcrl/=\\aoeuidhtns-;qjkxbmwvz' + '~!@#$%^&*(){}"<>PYFGCRL?+|AOEUIDHTNS_:QJKXBMWVZ'
DV2QW = str.maketrans(DVORAK, QWERTY)


def solve(hexs, termial_text):
    key = termial_text.split('-', 1)[1].strip('.')                 # "puzzle"
    ct = bytes.fromhex(hexs[::-1])                                  # "hsifwolb": reverse first
    raw = Blowfish(key.encode()).decrypt_ecb(ct)
    pad = raw[-1]
    assert 1 <= pad <= 8 and raw[-pad:] == bytes([pad]) * pad
    p1 = raw[:-pad].decode('ascii')
    body1, clue1 = p1[:p1.index('<CLUE:')], p1[p1.index('<CLUE:'):]
    p2 = body1.translate(DV2QW)
    body2, clue2 = p2[:p2.index('[CLUE:')], p2[p2.index('[CLUE:'):]
    pairs = [body2[i:i + 2] for i in range(0, len(body2), 2)]
    p3 = ''.join(pairs[::-1])
    body3, clue3 = p3[:p3.index('(CLUE:')], p3[p3.index('(CLUE:'):]
    even, odd = body3[0::2], body3[1::2]
    # the odd stream is "?THE ANSWER ... SPOT.N": its last character is the N of COMMON and its
    # first the question mark, so the OP's two streams are off by one place at the join
    question = even + odd[-1] + odd[0]
    answer_sentence = odd[1:-1]
    return dict(key=key, ciphertext_order='hex string reversed', mode='ECB, PKCS#7 padding',
                padding=pad, blowfish_plain=p1, blowfish_body=body1, clue_dvorak=clue1,
                dvorak_decoded=p2, dvorak_body=body2, clue_efcdab=clue2, pairs_reversed=p3,
                pairs_body=body3, clue_alt=clue3, alt_even=even, alt_odd=odd,
                question=question, answer_sentence=answer_sentence)


if __name__ == '__main__':
    import json
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    r8 = json.load(open(os.path.join(root, 'results', 'results.json')))['8']
    out = solve(r8['hex'], r8['termial_text'])
    for k in ('key', 'clue_dvorak', 'clue_efcdab', 'clue_alt', 'question', 'answer_sentence'):
        print(k, ':', out[k])
