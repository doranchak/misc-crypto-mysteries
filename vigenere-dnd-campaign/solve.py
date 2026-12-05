#!/usr/bin/env python3
"""Reproduce the decryption of u/craigjohnson2121's D&D Vigenere cipher.

Source: https://www.reddit.com/r/codes/comments/1l1j92c/i_need_help_with_a_vigenere_cipher_for_a_dd/

The 448-letter message is a chain of short pieces.  Each piece is an ordinary
Vigenere encipherment (A=0, C = P + K mod 26) whose key restarts at the first
letter of the piece.  Nine keys are used: NAMI, TREASURES, A SINGLE TEAR,
FIRST LOVE, GRAND ZOO, TERRIBLE COLD, LEMON, EARLY DEATH, SHOW AND TELL.
Five 3-letter groups and a 6-letter tail sit between pieces at the speaker
changes and do not decrypt under any key (treated as separators).

Inside the plaintext, runs of Z then Q follow 20 words.  The number of Zs (1-5)
and Qs (1-4) is a coordinate; the 20 coordinates fill a 5 x 4 grid exactly once.

Run:  python3 solve.py      (writes results.json next to this file)
"""
import json, os

HERE = os.path.dirname(os.path.abspath(__file__))
CT = ''.join(l.strip() for l in open(os.path.join(HERE, 'ct.txt')))
assert len(CT) == 448

# (start, end_exclusive, key)  -- key restarts at `start`; key None = separator
PIECES = [
    (0,   29,  'NAMI'),
    (29,  69,  'TREASURES'),
    (69,  72,  None),
    (72,  109, 'ASINGLETEAR'),
    (109, 134, 'FIRSTLOVE'),
    (134, 137, None),
    (137, 158, 'GRANDZOO'),
    (158, 175, 'FIRSTLOVE'),
    (175, 213, 'TERRIBLECOLD'),
    (213, 216, None),
    (216, 238, 'TERRIBLECOLD'),
    (238, 266, 'TREASURES'),
    (266, 283, 'LEMON'),
    (283, 300, 'ASINGLETEAR'),
    (300, 303, None),
    (303, 326, 'EARLYDEATH'),
    (326, 350, 'SHOWANDTELL'),
    (350, 374, 'LEMON'),
    (374, 377, None),
    (377, 408, 'GRANDZOO'),
    (408, 442, 'EARLYDEATH'),
    (442, 448, None),
]
KEY_SPACED = {'NAMI': 'NAMI', 'TREASURES': 'TREASURES', 'ASINGLETEAR': 'A SINGLE TEAR',
              'FIRSTLOVE': 'FIRST LOVE', 'GRANDZOO': 'GRAND ZOO', 'TERRIBLECOLD': 'TERRIBLE COLD',
              'LEMON': 'LEMON', 'EARLYDEATH': 'EARLY DEATH', 'SHOWANDTELL': 'SHOW AND TELL'}

# word boundaries of each piece's plaintext (for display only)
WORDS = {
    0:   'I WILL SHOW YOU WONDERS LET US BEGIN',
    29:  'SAID HIM TO THE SEA ZZZZZQQQ STRANGER ZZZZZQQQQ',
    72:  'THIS PLACE ZZZZQQQ IS NOT MY HOME ZZZQQQQ AND',
    109: 'I AM UNWELCOME SAID HER ZZZQQQ',
    137: 'WITH ME YOU ZZQQQ ARE HOME',
    158: 'NORTH ZQQQQ TO SOUTH',
    175: 'UNDERWATER ZZZZQ AND TO THE AIR ZZZZQQ SAID HE',
    216: 'A FORBIDDEN LOVE TREE ZZQQ',
    238: 'WITH ZZZZZQQ ANCHOR ZZQQQQ UPON A',
    266: 'SHARP ROCK ZQQ BEARS',
    283: 'NO FRUIT ZZQ SAID SHE',
    303: 'STOP ZZZZQQQQ FEARING THEM',
    326: 'AND ENTER ZZZZZQ INTO ZZZQQ A',
    350: 'NEW JOURNEY ZQ WITH ME SAID HE',
    377: 'THE TWO GO ZQQQ AND WHILE THE WORLD MAY',
    408: 'FALL ZZZQ A SHORT TIME IS BETTER THAN NONE',
}


def vdec(c, k):
    return ''.join(chr((ord(x) - ord(k[i % len(k)])) % 26 + 65) for i, x in enumerate(c))


def venc(p, k):
    return ''.join(chr((ord(x) + ord(k[i % len(k)]) - 130) % 26 + 65) for i, x in enumerate(p))


def main():
    out, plain, keystream = [], [], []
    for s, e, k in PIECES:
        c = CT[s:e]
        if k is None:
            out.append({'start': s, 'end': e - 1, 'key': None, 'ct': c, 'pt': None})
            plain.append('.' * len(c)); keystream.append('.' * len(c))
            continue
        p = vdec(c, k)
        assert p == WORDS[s].replace(' ', ''), (s, p)
        assert venc(p, k) == c
        out.append({'start': s, 'end': e - 1, 'key': k, 'key_spaced': KEY_SPACED[k], 'ct': c,
                    'pt': p, 'words': WORDS[s]})
        plain.append(p); keystream.append((k * 10)[:len(c)])
    P = ''.join(plain)

    # Z/Q tags: word before each run, (count Z, count Q)
    tags = []
    for s in sorted(WORDS):
        toks = WORDS[s].split()
        for i, t in enumerate(toks):
            if set(t) <= {'Z', 'Q'} and t.startswith('Z'):
                tags.append({'word': toks[i - 1], 'z': t.count('Z'), 'q': t.count('Q'), 'piece': s})
    cells = {(t['z'], t['q']) for t in tags}
    assert len(tags) == 20 and len(cells) == 20 and cells == {(z, q) for z in range(1, 6) for q in range(1, 5)}
    grid = [[next(t['word'] for t in tags if t['z'] == z and t['q'] == q) for q in range(1, 5)] for z in range(1, 6)]

    story = ' '.join(WORDS[s] for s in sorted(WORDS))
    clean = ' '.join(t for t in story.split() if not set(t) <= {'Z', 'Q'})
    res = {'source': 'https://www.reddit.com/r/codes/comments/1l1j92c/i_need_help_with_a_vigenere_cipher_for_a_dd/',
           'ciphertext': CT, 'pieces': out, 'plaintext_by_position': P, 'keystream': ''.join(keystream),
           'story_with_tags': story, 'story': clean, 'tags': tags, 'grid_rows_z_cols_q': grid,
           'separators': [o['ct'] for o in out if o['key'] is None]}
    json.dump(res, open(os.path.join(HERE, 'results.json'), 'w'), indent=1)

    for o in out:
        if o['key']:
            print(f"{o['start']:3d}-{o['end']:3d}  {o['key_spaced']:14s} {o['words']}")
        else:
            print(f"{o['start']:3d}-{o['end']:3d}  {'(separator)':14s} {o['ct']}")
    print('\nStory:', clean)
    print('\nZ/Q grid (row = number of Zs, column = number of Qs):')
    for z, row in enumerate(grid, 1):
        print(f'  {z}: ' + ' | '.join(row))


if __name__ == '__main__':
    main()
