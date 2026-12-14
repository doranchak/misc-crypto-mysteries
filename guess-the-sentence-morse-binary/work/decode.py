#!/usr/bin/env python3
"""Decode r/codebreak 9sjyu2 "Guess the sentence" (u/Sack_Boy-LBP11, 2018-10-30).

Layer 1: International Morse digits  ----- = 0, .---- = 1  (letter gap 1 space)
Layer 2: groups of 8 digits (word gap 5 spaces) = 8-bit ASCII bytes, MSB first.
Also decodes the Morse in the title and runs a few alternative readings as controls.

Usage: python3 -I work/decode.py results/archive/post.json results/
"""
import json, re, sys, os

MORSE = {
    '.-': 'A', '-...': 'B', '-.-.': 'C', '-..': 'D', '.': 'E', '..-.': 'F',
    '--.': 'G', '....': 'H', '..': 'I', '.---': 'J', '-.-': 'K', '.-..': 'L',
    '--': 'M', '-.': 'N', '---': 'O', '.--.': 'P', '--.-': 'Q', '.-.': 'R',
    '...': 'S', '-': 'T', '..-': 'U', '...-': 'V', '.--': 'W', '-..-': 'X',
    '-.--': 'Y', '--..': 'Z', '-----': '0', '.----': '1', '..---': '2',
    '...--': '3', '....-': '4', '.....': '5', '-....': '6', '--...': '7',
    '---..': '8', '----.': '9',
}


def printable_frac(bs):
    return sum(32 <= b < 127 for b in bs) / len(bs)


def main():
    src, outdir = sys.argv[1], sys.argv[2]
    rec = json.load(open(src))['data'][0]
    body, title = rec['selftext'], rec['title']

    gaps = sorted(set(len(g) for g in re.findall(r' +', body)))
    groups = body.split('     ')
    rows = []
    for gi, g in enumerate(groups):
        codes = g.split(' ')
        digits = ''.join(MORSE[c] for c in codes)
        assert set(digits) <= {'0', '1'} and len(digits) == 8, (gi, codes)
        v = int(digits, 2)
        rows.append((gi + 1, ' '.join(codes), digits, v, chr(v)))
    plain = ''.join(r[4] for r in rows)

    # controls: other ways one might read the same bits
    bits = [r[2] for r in rows]
    inv = bytes(int(''.join('1' if c == '0' else '0' for c in b), 2) for b in bits)
    lsb = bytes(int(b[::-1], 2) for b in bits)
    rev = bytes(int(b, 2) for b in bits[::-1])
    allbits = ''.join(bits)
    # 7-bit re-chunking of the whole stream (wrong framing)
    seven = bytes(int(allbits[i:i + 7], 2) for i in range(0, len(allbits) - 6, 7))

    # title: Morse tokens around the words
    toks = title.split(' ')
    left = title[:title.index('Guess')].strip()          # ". ... .-. --- --"
    right = title[title.index('sentence') + len('sentence'):].strip()  # "-- --- .-. ... ."
    left_dec = ''.join(MORSE[t] for t in left.split())
    right_dec = ''.join(MORSE[t] for t in right.split())

    os.makedirs(outdir, exist_ok=True)
    with open(os.path.join(outdir, 'transcription.tsv'), 'w') as f:
        f.write('#\tmorse\tbits\tdec\thex\tchar\n')
        for n, m, d, v, c in rows:
            f.write(f'{n}\t{m}\t{d}\t{v}\t{v:02X}\t{c!r}\n')
    with open(os.path.join(outdir, 'plaintext.txt'), 'w') as f:
        f.write(plain + '\n')
    rep = {
        'post_id': rec['id'], 'author': rec['author'], 'created_utc': rec['created_utc'],
        'title': title, 'title_left_morse': left, 'title_left_decoded': left_dec,
        'title_right_morse': right, 'title_right_decoded': right_dec,
        'title_left_is_string_reverse_of_right': left[::-1] == right,
        'body_chars': len(body), 'space_run_lengths': gaps,
        'n_bytes': len(rows), 'all_codes_are_0_or_1': True,
        'all_bytes_7bit': all(r[2][0] == '0' for r in rows),
        'plaintext': plain,
        'controls_printable_fraction': {
            'msb_first (used)': printable_frac(plain.encode()),
            'bits_inverted': printable_frac(inv),
            'lsb_first': printable_frac(lsb),
            '7bit_reframed': printable_frac(seven),
        },
        'reversed_byte_order': rev.decode('latin-1'),
    }
    with open(os.path.join(outdir, 'decode_report.json'), 'w') as f:
        json.dump(rep, f, indent=1, ensure_ascii=False)
    print('bytes', len(rows), 'gaps', gaps)
    print('title', repr(left_dec), repr(right_dec), 'mirror:', left[::-1] == right)
    print('plaintext:', plain)
    print('controls', rep['controls_printable_fraction'])


if __name__ == '__main__':
    main()
