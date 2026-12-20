#!/usr/bin/env python3
"""Decode / re-encode the r/codes hgsa8t ("An online friend sent me this...") cipher.

Layers (encoding direction):
  1. English plaintext, each word written backwards (word order kept)
  2. letter-by-letter phonetic Latin -> Cyrillic transliteration
  3. every character -> its decimal Unicode code point, as in an HTML entity &#NNNN;
     (the "#" clue); the "&#" and ";" are dropped, tokens separated by spaces
  4. leetspeak in reverse: digits 0 1 3 4 5 6 7 -> o i e a s g t (2 8 9 left as is)

Run:  python3 -I work/decode.py src/post_hgsa8t.json   (from the report folder)
Writes nothing; prints the chain step by step.
"""
import json
import sys

LEET = {'o': '0', 'i': '1', '2': '2', 'e': '3', 'a': '4',
        's': '5', 'g': '6', 't': '7', '8': '8', '9': '9'}
UNLEET = {v: k for k, v in LEET.items()}

# Latin -> Cyrillic letters seen in the message (phonetic transliteration)
TRANSLIT = {'l': 'л', 'o': 'о', 'e': 'е', 'h': 'х', 't': 'т', 'y': 'ы', 'a': 'а',
            'w': 'в', 'r': 'р', 'u': 'у', 'g': 'г', 'n': 'н', 'i': 'и', 'c': 'ц', 's': 'с'}
CYR2LAT = {v: k for k, v in TRANSLIT.items()}


def decode(ct):
    toks = ct.split()
    digits = [''.join(LEET[c] for c in t) for t in toks]
    chars = ''.join(chr(int(d)) for d in digits)
    latin = ''.join(CYR2LAT.get(c, c) for c in chars)
    plain = ' '.join(w[::-1] for w in latin.split(' '))
    return toks, digits, chars, latin, plain


def encode(pt):
    rev = ' '.join(w[::-1] for w in pt.split(' '))
    cyr = ''.join(TRANSLIT.get(c, c) for c in rev)
    nums = [str(ord(c)) for c in cyr]
    return ' '.join(''.join(UNLEET[d] for d in n) for n in nums)


def main():
    post = json.load(open(sys.argv[1]))['data'][0]
    ct = post['selftext'].split('\n')[0].strip()
    toks, digits, chars, latin, plain = decode(ct)
    print('tokens          :', len(toks))
    print('distinct tokens :', len(set(toks)))
    # positional alphabet check
    for pos in range(4):
        print(f'  symbols at position {pos + 1}:', ''.join(sorted({t[pos] for t in toks if len(t) == 4})),
              '| tokens of length 2:', sorted({t for t in toks if len(t) != 4}))
    print('symbols used overall:', ''.join(sorted(set(''.join(toks)))), '(10 = one per decimal digit)')
    print('decimal         :', ' '.join(digits))
    print('code point range:', min(int(d) for d in digits if d != '32'), '-',
          max(int(d) for d in digits if d != '32'), '(U+0430 а .. U+044B ы), plus 32 = space')
    print('as &#entities;  :', ''.join('&#' + d + ';' for d in digits))
    print('Unicode text    :', chars)
    print('transliterated  :', latin)
    print('words reversed  :', plain)
    re = encode(plain)
    print('re-encode matches posted ciphertext exactly:', re == ct)
    rot13 = post['selftext'].split('\n')[-1]
    tr = str.maketrans('ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz',
                       'NOPQRSTUVWXYZABCDEFGHIJKLMnopqrstuvwxyzabcdefghijklm')
    print('last selftext line ROT13:', repr(rot13), '->', rot13.translate(tr))


if __name__ == '__main__':
    main()
