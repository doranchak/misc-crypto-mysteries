#!/usr/bin/env python3
"""Verify the double "row-column-row" transposition solution of the Mike's Mic
LOST Season 3 recap code (solution by Reddit u/Dependent_Sail6811 / Discord Rhubala,
second key identified by u/ayesha_brown and partypine).

Usage:  python3 decrypt.py            (run from anywhere; paths are relative to this file)
Writes ../results/decrypt_log.txt
"""
import os, json

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, '..', 'results', 'decrypt_log.txt')

# 23 corner codes, one per episode card (S3E1..S3E23), as read from the video frames.
# Backslash = "\" ; the 23rd card shows only six backslashes.
CODES = [
    'ISEAEMR', 'HCCISET', 'KETS11O', 'AAISS2L', 'EEPMSDC', '3HTIEOA', '2LDFEHT',
    'EARFEOE', 'APRRENA', 'HSF6N2M', 'RSS1RIE', 'NC43HEO', '1AOOTPI', 'E5S3EK3',
    'JCI4CFA', '3BA1KH9', '525EH54', 'JK3FHG8', '9EH\\\\\\8', '\\K9\\\\\\2',
    '//9\\\\7\\', '\\\\\\\\4JG', '\\\\\\\\\\\\',
]
KEY1 = 'SHESAIDSHEKNOWSYOURBEARDSFAKETOM'   # "She said she knows your beard's fake, Tom" (no IS)
KEY2 = '4815162342'                         # the Numbers 4 8 15 16 23 42 run together


def order(key):
    """Rank of each key position (0-based), ties broken left to right."""
    idx = sorted(range(len(key)), key=lambda i: (key[i], i))
    rank = [0] * len(key)
    for r, i in enumerate(idx):
        rank[i] = r
    return rank


def rcr_decrypt(text, key):
    """Row-column-row: write text in rows of len(key) under the SORTED key,
    move the columns back into key order, read off by rows.
    Equivalent: plain[row*w + i] = cipher[row*w + rank[i]]."""
    w = len(key)
    rank = order(key)
    out = []
    for r0 in range(0, len(text), w):
        row = text[r0:r0 + w]
        if len(row) < w:
            # short last row: only columns whose rank < len(row) are filled
            # (not needed here: 160 = 5x32 and 160 = 16x10)
            raise ValueError('short row')
        out.append(''.join(row[rank[i]] for i in range(w)))
    return ''.join(out)


def rcr_encrypt(text, key):
    w = len(key)
    rank = order(key)
    out = []
    for r0 in range(0, len(text), w):
        row = text[r0:r0 + w]
        c = [''] * w
        for i in range(w):
            c[rank[i]] = row[i]
        out.append(''.join(c))
    return ''.join(out)


def main():
    log = []
    p = lambda *a: log.append(' '.join(str(x) for x in a))
    ct = ''.join(CODES)
    p('codes:', len(CODES), 'ciphertext length:', len(ct))
    p('ciphertext:', ct)
    p('key1:', KEY1, len(KEY1), 'ranks (1-based):', [r + 1 for r in order(KEY1)])
    p('key2:', KEY2, len(KEY2), 'ranks (1-based):', [r + 1 for r in order(KEY2)])
    mid = rcr_decrypt(ct, KEY1)
    p('after key1 (intermediate):', mid)
    pt = rcr_decrypt(mid, KEY2)
    p('after key2:', pt)
    clean = pt.replace('\\', '').replace('/', '')
    p('slashes removed:', len(pt) - len(clean))
    p('PLAINTEXT:', clean)
    # round trip
    assert rcr_encrypt(rcr_encrypt(pt, KEY2), KEY1) == ct
    p('round trip encrypt(plaintext) == ciphertext: OK')
    # Rhubala's published intermediate (backslashes collapsed from the markdown escape)
    pub_mid = ('ISRSITESEHKS1P2M1EAACSAMLIEECEOTELIASFHPDEEEAARHRNE30DOTR2CHAEFTOIRTSN2PESCHE3IE0SANSF0MER'
               '641513JACKKKI31FH259FEE85CA344HBJ93GH542KJH/8G/997')
    p('matches published intermediate prefix (0 read as O):',
      mid.replace('\\', '').startswith(pub_mid.replace('0', 'O')))
    pub_pt = ('THISSERIESMAKESA121PIECESCALEMAPOFTHEISLANDHEREARETHE23COORDINATESFORTHE23PIECESFROMSEASON3'
              'K6A4C11J5F9K2K5I1H3C4F3E4E5A8G2H5B4J3H9G7K9J9H8')
    p('matches published plaintext:', clean == pub_pt)
    # transposition sanity: same symbol multiset on both sides (independent of keys)
    from collections import Counter
    p('symbol counts identical (ciphertext vs plaintext+22 slashes):', Counter(ct) == Counter(pt))
    p('counts of the ambiguous glyphs in ciphertext: O=%d 0=%d I=%d 1=%d F=%d 5=%d' % tuple(
        ct.count(c) for c in 'O0I1F5'))
    p('counts in plaintext:                         O=%d 0=%d I=%d 1=%d F=%d 5=%d' % tuple(
        clean.count(c) for c in 'O0I1F5'))
    # variants seen in community transcriptions
    for label, swap in [('E3 KETS110 (digit zero)', ('KETS11O', 'KETS110')),
                        ('E14 EFS3EK3 (r/codes post)', ('E5S3EK3', 'EFS3EK3')),
                        ('E12 NC43HEQ (r/codes post)', ('NC43HEO', 'NC43HEQ'))]:
        alt = ct.replace(*swap)
        out = rcr_decrypt(rcr_decrypt(alt, KEY1), KEY2).replace('\\', '').replace('/', '')
        diff = [i for i in range(len(out)) if out[i] != clean[i]]
        p('variant %-28s -> plaintext differs at position(s) %s: %s' % (
            label, diff, ' '.join('%s->%s' % (clean[i], out[i]) for i in diff)))
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    open(OUT, 'w').write('\n'.join(log) + '\n')
    print('\n'.join(log))
    json.dump({'codes': CODES, 'ciphertext': ct, 'key1': KEY1, 'key2': KEY2,
               'intermediate': mid, 'plaintext_raw': pt, 'plaintext': clean},
              open(os.path.join(HERE, '..', 'results', 'solution.json'), 'w'), indent=1)


if __name__ == '__main__':
    main()
