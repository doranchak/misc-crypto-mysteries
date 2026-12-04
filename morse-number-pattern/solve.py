"""Decode / re-encode the r/codes 1yciuxu Morse number cipher (u/PastCharity3372).

Square (6x6, row-major, rows/cols numbered 1-6):
    1: A B C D E F
    2: G H I J K L
    3: M N O P Q R
    4: S T U V W X
    5: Y Z 1 2 3 4
    6: 5 6 7 8 9 (space)
Key, repeating every 3 characters (spaces included): 58, 48, 84.
Each coordinate digit gets the matching key digit added.  Creator's carry quirk:
a digit sum of 10-12 just loses its 1; a sum of 13 or 14 carries 1 to the left.
When the tens sum carries (only possible with key 84), the token gets a leading 4.
"""
import json, sys
MORSE = open(__file__.rsplit('/', 1)[0] + '/data/morse.txt').read().strip()
POSTED = open(__file__.rsplit('/', 1)[0] + '/data/numbers.txt').read().split()
SQUARE = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ123456789 '
KEY = [(5, 8), (4, 8), (8, 4)]
MORSE_DIGITS = {'-----': '0', '.----': '1', '..---': '2', '...--': '3', '....-': '4',
                '.....': '5', '-....': '6', '--...': '7', '---..': '8', '----.': '9'}

def add_digit(a, b, carry_in=0):
    s = a + b + carry_in
    return s % 10, (1 if s >= 13 else 0)          # 10-12: no carry; 13-14: carry

def encode_char(ch, i):
    n = SQUARE.index(ch); r, c = n // 6 + 1, n % 6 + 1
    kr, kc = KEY[i % 3]
    units, carry = add_digit(c, kc)
    tens, carry2 = add_digit(r, kr, carry)
    return ('4' if carry2 else '') + str(tens) + str(units)

def encode(text):
    return [encode_char(ch, i) for i, ch in enumerate(text.upper())]

def decode_token(tok, i):
    """Invert encode_char by table lookup (the quirky carry makes it non-linear)."""
    for ch in SQUARE:
        if encode_char(ch, i) == tok: return ch
    return '?'

def decode(tokens):
    return ''.join(decode_token(t, i) for i, t in enumerate(tokens))

if __name__ == '__main__':
    from_morse = [''.join(MORSE_DIGITS[s] for s in w.split()) for w in MORSE.split(' / ')]
    assert from_morse == POSTED, 'Morse does not match posted numbers'
    pt = decode(POSTED)
    re = encode(pt)
    print(pt)
    print('tokens:', len(POSTED), 'round-trip exact:', re == POSTED)
    # the encoding is injective per key column (no two characters share a token)
    for j in range(3):
        toks = [encode_char(ch, j) for ch in SQUARE]
        assert len(set(toks)) == 36, j
    rows = [{'i': i, 'col': i % 3, 'token': t, 'char': pt[i]} for i, t in enumerate(POSTED)]
    json.dump({'plaintext': pt, 'key': ['58', '48', '84'], 'square': SQUARE, 'tokens': rows},
              open(__file__.rsplit('/', 1)[0] + '/results.json', 'w'), indent=1)
