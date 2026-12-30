#!/usr/bin/env python3
"""Decode (and re-encode) r/ciphers 1ywcmmr "тулезх👋👋👋" by u/hello14386.

Layers, outside in:
  1. 8-bit ASCII binary   -> text made of . - space /
  2. Morse                -> line 1: digits (each digit is 5 symbols; the
                             spaces fall after runs of 1-2 digits, so cut
                             every 5); line 2: the key -2 +5 -8 +2 -5 +8
  3. run-together decimal -> ASCII codes (a code starting with 1 is three
                             digits, any other is two)
  4. repeating key        -> add -2 +5 -8 +2 -5 +8 in turn
  => https://youtu.be/dQw4w9WgXcQ?is=h6KIW0nDR6G_9hsn  (Rick Astley,
     "Never Gonna Give You Up": a rickroll)
Title: тулезх = привет ("hi") Caesar +3 on the 33-letter Russian alphabet.

Usage:
  python3 decode.py                  decode the post; write ../transcription.txt
  python3 decode.py --encode TEXT    encode TEXT the same way (key as posted)
"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)

MORSE = {'0': '-----', '1': '.----', '2': '..---', '3': '...--', '4': '....-',
         '5': '.....', '6': '-....', '7': '--...', '8': '---..', '9': '----.',
         '+': '.-.-.', '-': '-....-', '/': '-..-.'}
REV = {v: k for k, v in MORSE.items()}
RU = 'абвгдеёжзийклмнопрстуфхцчшщъыьэюя'


def read_post():
    lines = open(os.path.join(ROOT, 'source', 'post.txt'), encoding='utf-8').read().splitlines()
    return [l.strip() for l in lines if re.fullmatch(r'[01 ]{50,}', l.strip())]


def bits_to_text(b):
    return ''.join(chr(int(x, 2)) for x in b.split())


def morse_digits(m):
    """Line 1: every group is a run of 5-symbol digit codes."""
    groups = m.split(' ')
    digits = ''.join(''.join(REV[g[i:i + 5]] for i in range(0, len(g), 5)) for g in groups)
    return groups, digits


def morse_key(m):
    """Line 2: '/' separates the key numbers; some letter gaps are missing
    ('+8' and the next '-' run together), so read greedily, longest code first."""
    out = []
    for w in m.split(' '):
        if w == '/':
            out.append(' ')
            continue
        i = 0
        while i < len(w):
            for n in (6, 5):
                if w[i:i + n] in REV and len(w[i:i + n]) == n:
                    out.append(REV[w[i:i + n]])
                    i += n
                    break
            else:
                raise ValueError('bad Morse at ' + w[i:])
    text = ''.join(out)
    return text, [int(x) for x in re.findall(r'[+-]\d+', text)]


def split_codes(d):
    codes, i = [], 0
    while i < len(d):
        n = 3 if d[i] == '1' else 2
        codes.append(int(d[i:i + n]))
        i += n
    return codes


def caesar_ru(s, k):
    return ''.join(RU[(RU.index(c) + k) % 33] if c in RU else c for c in s)


def encode(text, key):
    codes = [ord(c) - key[i % len(key)] for i, c in enumerate(text)]
    assert all(20 <= c <= 199 for c in codes), 'code out of range for run-together decimal'
    digits = ''.join(map(str, codes))
    # gaps after runs of 1-2 digits (any choice decodes the same)
    runs, i, flip = [], 0, 0
    while i < len(digits):
        n = 1 + flip
        runs.append(digits[i:i + n])
        i += n
        flip ^= 1
    morse = ' '.join(''.join(MORSE[d] for d in r) for r in runs)
    return ' '.join(format(ord(c), '08b') for c in morse)


def main():
    if len(sys.argv) > 2 and sys.argv[1] == '--encode':
        print(encode(' '.join(sys.argv[2:]), [-2, 5, -8, 2, -5, 8]))
        return
    b1, b2 = read_post()
    m1, m2 = bits_to_text(b1), bits_to_text(b2)
    groups, digits = morse_digits(m1)
    keytext, key = morse_key(m2)
    codes = split_codes(digits)
    plain = ''.join(chr(c + key[i % len(key)]) for i, c in enumerate(codes))
    title = caesar_ru('тулезх', -3)

    rows = []
    for i, c in enumerate(codes):
        k = key[i % len(key)]
        rows.append(f'{i + 1:3d}  {c:4d}  {k:+d}  {c + k:4d}  {chr(c + k)}')

    out = [
        'r/ciphers 1ywcmmr "тулезх👋👋👋" (u/hello14386, 2026-12-29): transcription and decode',
        'Produced by work/decode.py from source/post.txt.',
        '',
        f'LINE 1: {len(b1.split())} bytes of 8-bit binary -> ASCII:',
        m1,
        '',
        f'LINE 2: {len(b2.split())} bytes of 8-bit binary -> ASCII:',
        m2,
        '',
        'LINE 1 as Morse digits (each digit = 5 symbols; groups as posted):',
        ' '.join(''.join(REV[g[i:i + 5]] for i in range(0, len(g), 5)) for g in groups),
        '',
        f'Run together ({len(digits)} digits):',
        digits,
        '',
        'LINE 2 as Morse (/ = word gap):',
        keytext,
        f'Key: {" ".join(f"{k:+d}" for k in key[:6])} (written out {len(key) // 6} times; it repeats)',
        '',
        f'Digits split into {len(codes)} ASCII codes (starts with 1 -> 3 digits, else 2), key added:',
        '  #  code  key  new  char',
        *rows,
        '',
        'PLAINTEXT:',
        plain,
        '',
        'youtu.be/dQw4w9WgXcQ = "Rick Astley - Never Gonna Give You Up (Official Video)" (YouTube oEmbed).',
        'The "?is=" parameter looks like YouTube\'s "?si=" share tag with its letters swapped; players ignore it.',
        '',
        'TITLE: тулезх -> Caesar -3 on the Russian alphabet (а..я with ё, 33 letters) ->',
        f'{title} ("hi"), matching the waving hands 👋👋👋',
    ]
    with open(os.path.join(ROOT, 'transcription.txt'), 'w', encoding='utf-8') as f:
        f.write('\n'.join(out) + '\n')
    with open(os.path.join(HERE, 'layers.json'), 'w', encoding='utf-8') as f:
        json.dump({'bin1': b1, 'bin2': b2, 'morse1': m1, 'morse2': m2, 'groups': groups,
                   'digits': digits, 'key': key[:6], 'keytext': keytext, 'codes': codes,
                   'plain': plain, 'title': title}, f, ensure_ascii=False)
    print(plain)
    print('title:', title)
    # round trip: re-encoding gives a binary string that decodes the same way
    re_bits = encode(plain, key[:6])
    assert ''.join(chr(c + key[i % 6]) for i, c in enumerate(split_codes(morse_digits(bits_to_text(re_bits))[1]))) == plain
    print('round trip OK')


if __name__ == '__main__':
    main()
