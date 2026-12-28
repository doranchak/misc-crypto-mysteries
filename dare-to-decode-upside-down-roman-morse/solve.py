#!/usr/bin/env python3
"""Decoder, encoder and re-encoding check for r/Decoders 1yu0ac3
("I dare u to fully decode this to text. Hint it's just a sentence.", u/Winter_Ad_3308, 2026-12-26).

Encoding order (how the post was made):
  1. sentence      -> each character's Unicode code point in octal, unpadded, space-separated
  2. octal text    -> 8-bit binary of every character, space-separated
  3. binary text   -> 2-digit hex of every character, space-separated
  4. hex text      -> International Morse (letters split by " ", words by " / ")
  5. Morse text    -> decimal code of every Morse character as a Roman numeral, space-separated
                      ('-' = XLV, '.' = XLVI, ' ' = XXXII, '/' = XLVII)
  6. Roman text    -> every letter moved one key LEFT on its QWERTY row (I->U, V->C, L->K, X->Z)
  7. shifted text  -> turned upside down: string reversed, U->∩, C->Ɔ, K->ꓘ, Z->Z

Decoding runs the steps backwards. Usage:
  python3 solve.py                 decode source/ciphertext.txt, write results/, run the checks
  python3 solve.py --encode "TEXT" print the full ciphertext for TEXT
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))

FLIP = {'U': '∩', 'C': 'Ɔ', 'K': 'ꓘ', 'Z': 'Z'}          # upside-down glyphs used by the post
UNFLIP = {v: k for k, v in FLIP.items()}
UNFLIP['⋊'] = 'K'                                          # other common turned-K glyph
QWERTY = ['QWERTYUIOP', 'ASDFGHJKL', 'ZXCVBNM']
MORSE = {
    '0': '-----', '1': '.----', '2': '..---', '3': '...--', '4': '....-', '5': '.....', '6': '-....', '7': '--...',
    '8': '---..', '9': '----.', 'A': '.-', 'B': '-...', 'C': '-.-.', 'D': '-..', 'E': '.', 'F': '..-.',
}
MORSE_REV = {v: k for k, v in MORSE.items()}
ROMAN = [(1000, 'M'), (900, 'CM'), (500, 'D'), (400, 'CD'), (100, 'C'), (90, 'XC'), (50, 'L'), (40, 'XL'),
         (10, 'X'), (9, 'IX'), (5, 'V'), (4, 'IV'), (1, 'I')]
RVAL = {'I': 1, 'V': 5, 'X': 10, 'L': 50, 'C': 100, 'D': 500, 'M': 1000}


def kb_shift(s, d):
    out = []
    for ch in s:
        for row in QWERTY:
            if ch in row:
                ch = row[(row.index(ch) + d) % len(row)]
                break
        out.append(ch)
    return ''.join(out)


def to_roman(n):
    out = ''
    for v, r in ROMAN:
        while n >= v:
            out += r
            n -= v
    return out


def from_roman(r):
    total = 0
    for i, ch in enumerate(r):
        v = RVAL[ch]
        total += -v if i + 1 < len(r) and RVAL[r[i + 1]] > v else v
    if to_roman(total) != r:
        raise ValueError('not a canonical Roman numeral: ' + r)
    return total


# ---------------------------------------------------------------- encoder
def encode_layers(sentence):
    L = [sentence]
    L.append(' '.join(format(ord(c), 'o') for c in L[-1]))                      # 1 octal code points
    L.append(' '.join(format(ord(c), '08b') for c in L[-1]))                    # 2 binary
    L.append(' '.join(format(ord(c), '02x') for c in L[-1]))                    # 3 hex
    L.append(' / '.join(' '.join(MORSE[c.upper()] for c in w) for w in L[-1].split(' ')))  # 4 Morse
    L.append(' '.join(to_roman(ord(c)) for c in L[-1]))                         # 5 Roman numerals
    L.append(kb_shift(L[-1], -1))                                               # 6 QWERTY one key left
    L.append(''.join(FLIP.get(c, c) for c in reversed(L[-1])))                  # 7 upside down
    return L


# ---------------------------------------------------------------- decoder
NAMES = ['ciphertext (as posted)', 'turned right way up (reversed, ∩Ɔꓘ -> UCK)', 'QWERTY one key right',
         'Roman numerals -> characters (Morse)', 'Morse -> hex digits', 'hex -> characters (binary)',
         'binary -> characters (octal)', 'octal code points -> text']


def decode_layers(ct):
    ct = ' '.join(ct.split())
    L = [ct]
    L.append(''.join(UNFLIP.get(c, c) for c in reversed(L[-1])))
    L.append(kb_shift(L[-1], +1))
    L.append(''.join(chr(from_roman(w)) for w in L[-1].split()))
    L.append(' '.join(''.join(MORSE_REV[s] for s in w.split()) for w in L[-1].split('/')))
    hx = L[-1].split()
    # a leading half byte (cut off by the truncation) is kept as '?'
    L.append(''.join(chr(int(h, 16)) if len(h) == 2 else '?' for h in hx))
    L.append(''.join(chr(int(b, 2)) if len(b) == 8 else '?' for b in L[-1].split(' ')))
    L.append(''.join(chr(int(o, 8)) if o.isdigit() else '?' for o in L[-1].split(' ')))
    return L


def main():
    if len(sys.argv) > 2 and sys.argv[1] == '--encode':
        print(encode_layers(sys.argv[2])[-1])
        return
    ct = open(os.path.join(HERE, 'source', 'ciphertext.txt'), encoding='utf-8').read().strip()
    L = decode_layers(ct)
    os.makedirs(os.path.join(HERE, 'results'), exist_ok=True)
    with open(os.path.join(HERE, 'results', 'layers.txt'), 'w', encoding='utf-8') as f:
        for i, (name, text) in enumerate(zip(NAMES, L)):
            f.write(f'== layer {i}: {name} ({len(text)} chars)\n{text}\n\n')
    for i, (name, text) in enumerate(zip(NAMES, L)):
        show = text if len(text) <= 140 else text[:140] + ' ...'
        print(f'[{i}] {name} ({len(text)} chars)\n    {show!r}')

    final = L[-1]
    print('\nplaintext tail:', repr(final), [f'U+{ord(c):04X}' for c in final if c != '?'])

    # Check 1: every token is one of the four Roman-numeral words
    toks = ct.split()
    kinds = sorted(set(toks))
    print('token kinds:', kinds, 'count', len(toks))

    # Check 2: re-encode. The post is upside down, so it is the START of the full ciphertext
    # of a sentence ending "... X 🐶." for any X with an odd code point. Re-encoding such a
    # sentence must reproduce the post exactly as a prefix.
    results = {}
    for x in ['g', 'e', 'a', 'y', 'o', '!']:
        full = encode_layers('my do' + x + ' \U0001F436.')[-1]
        results[x] = full.startswith(ct)
    print('re-encode prefix match for "... X 🐶." with X in', results)
    bad = encode_layers('my dob \U0001F436.')[-1].startswith(ct)          # even code point: must fail
    print('control with even code point b (should be False):', bad)

    # How long the full post would have been
    for s in ['I love my dog \U0001F436.', 'The quick brown fox jumps over the lazy dog \U0001F436.']:
        print(f'full ciphertext length for {s!r}: {len(encode_layers(s)[-1])} chars')

    json.dump({'names': NAMES, 'layers': L, 'reencode_prefix_match': results, 'even_control': bad},
              open(os.path.join(HERE, 'results', 'layers.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)


if __name__ == '__main__':
    main()
