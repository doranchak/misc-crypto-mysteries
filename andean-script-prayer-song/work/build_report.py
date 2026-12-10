"""Build andean-script-prayer-song/index.html.

Run from the report folder:  python3 work/build_report.py
Needs glyphs.js (work/build_glyphs.py), andean.js, wordlist.js and img/prayer-song.png.
"""
import json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from transcription import WORDS, HALF_LEFT, HALF_RIGHT, letter_quad, to_img

ROOT = os.path.dirname(HERE)

# period dots: small blobs found at the inner end of the N, E, S and W spokes
STOPS = [(578.8, 339.8), (687.5, 442.5), (580.2, 563.5), (473.2, 452.0)]

FORM_GLYPH = {'init': 'initial', 'fin': 'final', 'iso': 'isolated', 'med': 'medial',
              'med2': 'medial2', 'med3': 'medial3'}
MULTI = {'A': 3, 'E': 2, 'O': 3, 'B': 2, 'H': 3, 'P': 2, 'Q': 2, 'R': 2}
FORM_LABEL = {'init': 'initial', 'fin': 'final', 'iso': 'isolated', 'med': 'medial',
              'med2': 'medial 2', 'med3': 'medial 3'}


def glyph_name(ch, form):
    f = FORM_GLYPH[form]
    if f == 'medial' and ch in MULTI:
        f = 'medial1'
    return f'{ch}_{f}'


def form_label(ch, form):
    lab = FORM_LABEL[form]
    if form == 'med' and ch in MULTI:
        lab = 'medial 1'
    return lab


words = []
for w in WORDS:
    fr = w['frame']
    angle = 45 * fr['k'] if fr['type'] == 'spoke' else 0
    lets = []
    for ch, form, a, b in w['letters']:
        q = letter_quad(fr, a, b)
        c = to_img(fr, (a + b) / 2, (HALF_RIGHT - HALF_LEFT) / 2)
        lab = to_img(fr, (a + b) / 2, -HALF_LEFT - 12)
        lets.append(dict(ch=ch, form=form_label(ch, form), glyph=glyph_name(ch, form),
                         quad=[[round(x, 1), round(y, 1)] for x, y in q],
                         c=[round(c[0], 1), round(c[1], 1)], lab=[round(lab[0], 1), round(lab[1], 1)],
                         len=abs(b - a)))
    if w['id'] == 'i':   # the pronoun I is a sign of its own, unlike the chart's isolated I
        lets[0]['form'] = 'pronoun sign'
    words.append(dict(id=w['id'], text=w['text'], group=w['group'], compact=bool(w.get('compact')),
                      angle=angle, letters=lets))

ORDER = ['hymn', 'of1', 'penance', 'song', 'of2', 'sorrow',
         'i', 'worship', 'we', 'pray', 'all', 'guilt', 'away',
         'the1', 'fire', 'the2', 'flame', 'of3', 'faceless', 'fame']
assert sorted(ORDER) == sorted(w['id'] for w in words)

DATA = dict(words=words, stops=STOPS, order=ORDER, half=[HALF_LEFT, HALF_RIGHT])

TEMPLATE = open(os.path.join(HERE, 'template.html'), encoding='utf-8').read()
html = TEMPLATE.replace('/*__DATA__*/null', json.dumps(DATA, separators=(',', ':')))
open(os.path.join(ROOT, 'index.html'), 'w', encoding='utf-8').write(html)
n_letters = sum(len(w['letters']) for w in words)
print('wrote index.html:', len(words), 'words,', n_letters, 'letters,', len(html) // 1024, 'KB')
