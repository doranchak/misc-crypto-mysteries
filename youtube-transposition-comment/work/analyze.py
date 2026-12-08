"""Statistics, key recovery and verification for the YouTube-comment transposition.
Writes ../results.json.  Run:  python3 analyze.py   (from this folder)

1. letter counts / index of coincidence  -> English letters, so a transposition
2. colossus Myszkowski rank vector       -> keyword DAVIDORANCHAK
3. re-encipher the plaintext             -> must equal the posted ciphertext
4. same keyword as an ordinary columnar  -> shows why the columnar searches missed it
"""
import json, os
from collections import Counter
from mysz import encrypt, decrypt

HERE = os.path.dirname(os.path.abspath(__file__))
POSTED = open(os.path.join(HERE, 'ct.txt')).read().strip()
CT = POSTED.replace(' ', '')
KEY = 'DAVIDORANCHAK'
RANKS = [5, 2, 12, 7, 5, 10, 11, 2, 9, 3, 6, 2, 8]   # colossus output (colossus_myszkowski_log.txt)

ENGLISH = dict(zip('ETAOINSHRDLCUMWFGYPBVKJXQZ',
    [12.7, 9.1, 8.2, 7.5, 7.0, 6.7, 6.3, 6.1, 6.0, 4.3, 4.0, 2.8, 2.8, 2.4, 2.4, 2.2, 2.0, 2.0, 1.9, 1.5, 1.0, 0.8, 0.15, 0.15, 0.1, 0.07]))


def columnar_encrypt(pt, key):
    """Ordinary keyed columnar: ties broken left to right, every column read top-down."""
    w = len(key)
    order = sorted(range(w), key=lambda j: (key[j], j))
    return ''.join(pt[j::w] for j in order)


def main():
    n = len(CT)
    cnt = Counter(CT)
    ic = sum(v * (v - 1) for v in cnt.values()) / (n * (n - 1))
    pt = decrypt(CT, KEY)

    # rank vector -> same pattern as the keyword?
    def pattern(seq):
        u = sorted(set(seq)); return [u.index(x) for x in seq]
    rank_match = pattern(RANKS) == pattern(KEY)

    # reading order of the key groups and the ciphertext span each one fills
    w = len(KEY); rows = -(-n // w)
    groups, pos = [], 0
    for ch in sorted(set(KEY)):
        cols = [j for j, k in enumerate(KEY) if k == ch]
        size = sum(1 for r in range(rows) for j in cols if r * w + j < n)
        groups.append(dict(letter=ch, columns=[c + 1 for c in cols], start=pos + 1, end=pos + size,
                           text=CT[pos:pos + size]))
        pos += size

    col_ct = columnar_encrypt(pt, KEY)
    res = dict(
        ciphertext_posted=POSTED, ciphertext=CT, length=n,
        counts=dict(sorted(cnt.items(), key=lambda kv: -kv[1])),
        english_percent=ENGLISH,
        ic=round(ic, 5), ic_times_26=round(ic * 26, 3),
        vowels=sum(cnt[v] for v in 'AEIOU'),
        cipher='Myszkowski transposition', keyword=KEY, width=w,
        grid=f'{n // w} full rows of {w} + a last row of {n % w}',
        colossus_rank_vector=RANKS, rank_vector_matches_keyword=rank_match,
        reading_groups=groups,
        plaintext=pt,
        reencrypt_matches=encrypt(pt, KEY) == CT,
        grouped_reencrypt_matches=' '.join(encrypt(pt, KEY)[i:i + 5] for i in range(0, n, 5)) == POSTED,
        ordinary_columnar_same_key_differs_at=sum(a != b for a, b in zip(col_ct, CT)),
    )
    json.dump(res, open(os.path.join(HERE, '..', 'results.json'), 'w'), indent=1)
    print('IC x26', res['ic_times_26'], '| rank vector = keyword pattern:', rank_match,
          '| re-encrypt matches:', res['reencrypt_matches'], res['grouped_reencrypt_matches'],
          '| ordinary columnar differs at', res['ordinary_columnar_same_key_differs_at'], 'of', n)
    print(pt)


if __name__ == '__main__':
    main()
