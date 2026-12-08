#!/usr/bin/env python3
"""Build liber-loagaeth/index.html from work/template.html and the JSON results in work/data/.

Run from this folder:  python3 build_report.py
Inputs (made by the scripts in work/, see the report's "Reproduce" section):
  work/data/loagaeth_corpus.json, results.json, vowel_shift.json, calls_overlap.json,
  block7b.json, soyga_check.json, tfr_9a_compare.json
Also writes transcription.txt (all tables in reading order) and transcription.json.
"""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
D = os.path.join(HERE, 'work', 'data')


def load(name):
    return json.load(open(os.path.join(D, name)))


IIIF = ('https://iiif.archive.org/image/iiif/3/13.-part-13-enochian-merged-file-liber-loagaeth_20250830'
        '%2F13.%29%20Part%2013%20-%20Enochian%20%28MERGED%20FILE%29%20Liber%20Loagaeth_jp2.zip'
        '%2F13.%29%20Part%2013%20-%20Enochian%20%28MERGED%20FILE%29%20Liber%20Loagaeth_jp2'
        '%2F13.%29%20Part%2013%20-%20Enochian%20%28MERGED%20FILE%29%20Liber%20Loagaeth_')


def ms_page(lid):
    """archive.org page index of the photographic copy for a leaf side (None if not in the set)"""
    L, side = int(lid[1:-1]), lid[-1]
    if L <= 21:
        return 13 + (L - 2) * 2 + (0 if side == 'a' else 1)
    if L == 22:
        return 53 if side == 'a' else None
    return 54 + (L - 23) * 2 + (0 if side == 'a' else 1)


def main():
    C = load('loagaeth_corpus.json')
    R = load('results.json')
    leaves = []
    for l in C['leaves']:
        leaves.append({'id': l['id'][1:], 'folio': l['folio'], 'layout': l['layout'], 'title': l['title'],
                       'grid': l['grid'], 'orient': l['orient'], 'lines': l['rows'] if l['layout'] == 'diagonal' else None,
                       'irregular': l['irregular'], 'ms': ms_page(l['id'])})
    keep = ['sizes', 'freq', 'stats', 'sukhotin', 'xent', 'sorted_profile', 'mono', 'skip', 'blocks', 'long_repeats',
            'calls_overlap', 'gloss_hits', 'per_leaf']
    res = {k: R[k] for k in keep}
    res['words'] = {k: {kk: vv for kk, vv in v.items()} for k, v in R['words'].items()}
    # direction summary
    dirs = R['directions']
    res['directions'] = dirs
    sg = load('soyga_check.json')
    data = {
        'leaves': leaves,
        'leaf1_words': C['leaf1_words'],
        'glosses': C['glosses'],
        'res': res,
        'vshift': load('vowel_shift.json'),
        'calls_ctl': load('calls_overlap.json'),
        'b7': load('block7b.json'),
        'soyga': sg,
        'tfr': load('tfr_9a_compare.json'),
        'iiif': IIIF,
    }
    js = json.dumps(data, separators=(',', ':'), ensure_ascii=False)
    tpl = open(os.path.join(HERE, 'work', 'template.html'), encoding='utf-8').read()
    html = tpl.replace('/*__DATA__*/null', js)
    open(os.path.join(HERE, 'index.html'), 'w', encoding='utf-8').write(html)
    # plain transcription exports (letters only, reading order; derived from Peterson's edition)
    with open(os.path.join(HERE, 'transcription.txt'), 'w', encoding='utf-8') as f:
        f.write('# Liber Loagaeth tables (BL Sloane MS 3189), letters only, in reading order.\n')
        f.write('# Derived from Joseph H. Peterson\'s transcription, https://www.esotericarchives.com/dee/sl3189.htm\n')
        f.write('# grid/series leaves: 49 rows as written left to right ("." = empty cell);\n')
        f.write('# diagonal leaves 29a-48b: Peterson\'s lines = anti-diagonals of the 49x49 square, read from lower left.\n')
        for l in C['leaves']:
            f.write('\n## leaf %s (f. %s, %s) %s\n' % (l['id'][1:], l['folio'], l['layout'], l['title']))
            rows = l['grid'] if l['layout'] != 'diagonal' else l['rows']
            for i, r in enumerate(rows):
                f.write('%2d %s\n' % (i + 1, r))
        f.write('\n## leaf 1 words (Sl. 3188 ff. 68v-80 + Sl. 3189 ff. 1-9; syllable-joined, accents dropped)\n')
        words = C['leaf1_words']
        for i in range(0, len(words), 14):
            f.write(' '.join(words[i:i + 14]) + '\n')
    json.dump({'source': C['source'], 'leaves': [{'id': l['id'][1:], 'folio': l['folio'], 'layout': l['layout'],
               'title': l['title'], 'grid': l['grid'], 'orient': l['orient'], 'lines': l['rows']} for l in C['leaves']],
               'leaf1_words': C['leaf1_words']},
              open(os.path.join(HERE, 'transcription.json'), 'w'), ensure_ascii=False)
    print('index.html', len(html) // 1024, 'KB')


if __name__ == '__main__':
    main()
