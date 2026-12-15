#!/usr/bin/env python3
"""Decode u/OmgItsPanCake's "Decipher This" (r/decipher 4aynhw, 2016-03-18).

Run from anywhere:  python3 -I work/decode.py
Reads  ../src/arcticshift_post_4aynhw.json  (raw selftext from Arctic Shift)
Writes ../results/decode.txt and ../results/alignment.tsv
"""
import json, os, math

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
SRC = os.path.join(ROOT, 'src', 'arcticshift_post_4aynhw.json')
OUT = os.path.join(ROOT, 'results')

# The copy the user gave (runs of 1s separated by " 0 "), for a cross-check.
USER_COPY = ("11111111 0 11111111111111111111 0 11111111111111111111 0 1111111111111111 0 "
             "1111111111111111111111111111111111111 0 11111111111111111111111111111111111111 0 "
             "1111111111111111111111111 0 11111111111111111 0 11111111111 0 11111111111111111111 0 "
             "111111111111 0 11111111111111111111111 0 111111111 0 1111111111111111111111111111111 0 "
             "111111 0 11111 0 111 0 1111111111111111111111 0 111111111111111 0 "
             "111111111111111111111111111111111 0 111111111111111111 0 111111111 0 "
             "111111111111111111111111111111111111111 0 111111111111111 0 11111111111111 0 111111111 0 "
             "111111111111111 0 11111111111111 0 11111111111111111111111111111111111111111 0 "
             "11111111111111111111111 0 111111111 0 11111111111 0 111111111 0 "
             "11111111111111111111111111111111111111111 0 111111111 0 11111111111111 0 1111 0 111 0 "
             "111111111111111111111111 0 111111111111111111111111111111111111111 0 1111111111111111 0 "
             "11111111 0 1111111111111111 0 11111111111111111111111111111111111111111 0 1111111111111 0 "
             "1 0 111111111 0 11111111111111 0 11111111111111111111111111111111111111111 0 "
             "1111111111111111 0 1 0 1111111 0 111")


def runs_of(text):
    toks = text.split()
    assert all(set(t) <= {'0', '1'} for t in toks)
    # every token is either all-1s or the single separator "0"
    assert all(t == '0' or set(t) == {'1'} for t in toks)
    # strict alternation run / 0 / run ...
    assert toks[0] != '0' and toks[-1] != '0'
    assert all((t == '0') == (i % 2 == 1) for i, t in enumerate(toks))
    return [len(t) for t in toks if t != '0']


# Code table: a-z = 1-26 (A1Z26), 0-9 = 27-36, then punctuation.
TABLE = {i + 1: chr(97 + i) for i in range(26)}
TABLE.update({27 + d: str(d) for d in range(10)})
TABLE.update({37: ':', 38: '/', 39: '.', 41: '/'})   # 40 never occurs

# Independently known target (The Hidden Wiki, 2014-2017 v2 onion address)
TARGET = 'http://zqktlwi4fecvo6ri.onion/wiki/index.php/Main_Page'


def enc_char(c):
    c = c.lower()
    if 'a' <= c <= 'z':
        return ord(c) - 96
    if c.isdigit():
        return 27 + int(c)
    return {':': 37, '/': 41, '.': 39, '_': 41}.get(c)


def main():
    post = json.load(open(SRC))['data'][0]
    runs = runs_of(post['selftext'])
    user = runs_of(USER_COPY)
    lines = []
    P = lines.append
    P('post id 4aynhw  author u/%s  title %r  created_utc %d' % (post['author'], post['title'], post['created_utc']))
    P('runs from raw selftext: %d values; identical to user copy: %s' % (len(runs), runs == user))
    P('values: ' + ' '.join(map(str, runs)))
    P('min %d max %d distinct %d total ones %d' % (min(runs), max(runs), len(set(runs)), sum(runs)))
    dec = ''.join(TABLE.get(v, '?') for v in runs)
    P('literal decode: ' + dec)

    # Align with the known URL. "://" is written with two codes (37 38), so map
    # target index 6 (second slash) to nothing.
    tgt = TARGET[:6] + TARGET[7:]          # 'http:/' + rest  (53 chars)
    assert len(tgt) == len(runs), (len(tgt), len(runs))
    rows, mism = [], []
    for i, (v, t) in enumerate(zip(runs, tgt)):
        d = TABLE.get(v, '?')
        exp = enc_char(t)
        if i == 5:
            exp = 38   # the single '/' code standing for '//'
        ok = (v == exp)
        rows.append((i + 1, v, d, t, exp, ok))
        if not ok:
            mism.append((i + 1, v, d, t, exp))
    nok = sum(r[-1] for r in rows)
    P('alignment with %s : %d/%d codes agree' % (TARGET, nok, len(rows)))
    for m in mism:
        P('  pos %2d: wrote %2d (%s) where %r = %d expected (off by %+d)' % (m[0], m[1], m[2], m[3], m[4], m[1] - m[4]))
    # Chance level: a random value 1..41 hits a given code with p = 1/41.
    k, n = nok, len(rows)

    def log10_binom_pmf(j):
        return ((math.lgamma(n + 1) - math.lgamma(j + 1) - math.lgamma(n - j + 1)) / math.log(10)
                + j * math.log10(1 / 41) + (n - j) * math.log10(40 / 41))
    tail = max(log10_binom_pmf(j) for j in range(k, n + 1))
    P('chance of >= %d/%d agreements for random codes 1-41: about 10^%.0f '
      '(inflated: punctuation codes were read off this text)' % (k, n, tail))
    # Fair test: only positions whose expected char is a letter, where the
    # A1Z26 value is fixed in advance and nothing was fitted.
    let = [r for r in rows if r[3].isalpha()]
    k, n = sum(r[-1] for r in let), len(let)
    tail = max(log10_binom_pmf(j) for j in range(k, n + 1))
    P('letters only (A1Z26 fixed a priori): %d/%d agree; chance for random codes 1-41 about 10^%.0f' % (k, n, tail))
    corrected = ''.join(r[3] for r in rows)
    P('corrected reading: ' + TARGET)

    # usage table
    from collections import Counter
    cnt = Counter(runs)
    P('')
    P('code -> char (count in ciphertext)')
    for v in range(1, 42):
        P('  %2d -> %-2s  x%d' % (v, TABLE.get(v, '-'), cnt.get(v, 0)))

    os.makedirs(OUT, exist_ok=True)
    open(os.path.join(OUT, 'decode.txt'), 'w').write('\n'.join(lines) + '\n')
    with open(os.path.join(OUT, 'alignment.tsv'), 'w') as f:
        f.write('pos\tcode\tliteral\texpected_char\texpected_code\tagree\n')
        for r in rows:
            f.write('%d\t%d\t%s\t%s\t%d\t%s\n' % r)
    print('\n'.join(lines[:12]))


if __name__ == '__main__':
    main()
