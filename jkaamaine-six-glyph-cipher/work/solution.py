"""Solution of the u/jkaamaine six-glyph pair cipher (r/codes i6ky8u, 2020-08-09).

Reading rule: glyphs go in pairs (6 x 6 = 36 pair symbols). Lines alternate direction
letter-by-letter (boustrophedon): lines 1, 3, 5 run left-to-right, lines 2 and 4 run
right-to-left, but each pair's two glyphs are always written left-to-right.
"""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import LINES, GLYPHS

# pair -> plaintext (letters, the three space kinds seen in the text, and the full stop)
KEY = {
    'GJ': 'T', 'Gs': 'E', 'GL': 'O', 'GI': 'R', 'TI': 'A', 'sG': 'H', 'Ls': 'I', 'JL': 'W',
    'LI': 'N', 'IJ': 'M', 'JI': 'F', 'Js': 'Y', 'IG': 'L', 'LT': 'S', 'LG': 'D', 'GG': 'U',
    'IL': 'K', 'JJ': 'B',
    'II': ' cc', 'sI': ' vc', 'Is': ' cv',   # word spaces: consonant_consonant, vowel_consonant, consonant_vowel
    'sL': '.',
}
SPACE_NAMES = {' cc': 'space after a consonant, before a consonant',
               ' vc': 'space after a vowel, before a consonant',
               ' cv': 'space after a consonant, before a vowel'}

def pairs(line):
    return [line[i:i + 2] for i in range(0, len(line), 2)]

def reading_order(lines=LINES):
    """Pairs in reading order, with (line, position-from-left) of each."""
    out = []
    for li, line in enumerate(lines):
        ps = list(enumerate(pairs(line)))
        if li % 2 == 1:
            ps = ps[::-1]
        out += [(li, k, p) for k, p in ps]
    return out

def decode(lines=LINES, raw=False):
    s = ''
    for li, k, p in reading_order(lines):
        v = KEY.get(p, '[' + p + ']')
        s += v if raw else (' ' if v.startswith(' ') else v)
    return s

if __name__ == '__main__':
    here = os.path.dirname(os.path.abspath(__file__))
    res = os.path.join(here, '..', 'results')
    pt = decode()
    print(pt)
    open(os.path.join(res, 'plaintext.txt'), 'w').write(
        pt + '\n\nWith the two letters the writer left out restored:\n'
        'IF YO[U] REALLY WANT TO KNOW THE TRUT[H] I DONT REMEMBER THE REST OF IT. WHAT A SHAME.\n')
    allpairs = [a + b for a in GLYPHS for b in GLYPHS]
    unused = [p for p in allpairs if p not in KEY]
    json.dump({'glyph_codes': {'s': 'short vertical bar (lower half)', 'I': 'long vertical bar',
                               'L': 'L corner (bar at bottom, stem left)', 'J': 'mirrored L (bar at bottom, stem right)',
                               'G': 'Gamma corner (bar at top, stem left)', 'T': 'mirrored Gamma (bar at top, stem right)'},
               'reading_rule': 'pairs; lines 1,3,5 left-to-right, lines 2,4 right-to-left by pair (pair glyph order unchanged)',
               'key': KEY, 'space_kinds': SPACE_NAMES, 'unused_pairs': unused,
               'letters_not_in_text': [c for c in 'ABCDEFGHIJKLMNOPQRSTUVWXYZ' if c not in KEY.values()]},
              open(os.path.join(res, 'key.json'), 'w'), indent=1)
    with open(os.path.join(res, 'transcription.txt'), 'w') as f:
        f.write('# Glyph codes: s=short bar, I=long bar, L=L, J=mirrored L, G=Gamma, T=mirrored Gamma\n')
        f.write('# As written on the page (left to right on every line):\n')
        for l in LINES:
            f.write(' '.join(pairs(l)) + '\n')
        f.write('\n# In reading order (lines 2 and 4 reversed pair by pair), with plaintext:\n')
        for li, line in enumerate(LINES):
            ps = pairs(line)
            if li % 2 == 1:
                ps = ps[::-1]
            f.write(' '.join(ps) + '\n')
            f.write(' '.join((KEY[p][0] if not KEY[p].startswith(' ') else '_').rjust(2) for p in ps) + '\n')
    print('unused pairs:', len(unused), ' '.join(unused))
