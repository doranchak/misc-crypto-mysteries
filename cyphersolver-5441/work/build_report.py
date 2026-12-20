#!/usr/bin/env python3
"""Build index.html for cyphersolver no. 5441 (AHNOB SANTA CRUZ C.51 D.157).

Reads the CC BY 4.0 files of Craig Vander Galien's edition (src/craigvg/repo), this report's own results
(results/decode_d157.json, results/brackx_crosscheck.json) and work/cipher1635.js; writes ../index.html.
Run after work/decode_d157.py and work/brackx_crosscheck.py:  python3 -I work/build_report.py
"""
import json, os, re, sys

HERE = os.path.dirname(os.path.abspath(sys.argv[0]))
ROOT = os.path.dirname(HERE)
CV = os.path.join(ROOT, 'src', 'craigvg', 'repo')


def tsv(path):
    with open(path, encoding='utf-8') as f:
        rows = [l.rstrip('\n').split('\t') for l in f if l.strip()]
    return rows[1:]


alpha = [r[:4] + [''] * (4 - len(r[:4])) for r in tsv(os.path.join(CV, 'key1635', 'alphabet_syllables.tsv'))]
nomen = [r[:4] + [''] * (4 - len(r[:4])) for r in tsv(os.path.join(CV, 'key1635', 'nomenclator.tsv'))]
dec = json.load(open(os.path.join(ROOT, 'results', 'decode_d157.json'), encoding='utf-8'))
brx = json.load(open(os.path.join(ROOT, 'results', 'brackx_crosscheck.json'), encoding='utf-8'))

# Lines as item lists (CLEAR blocks count as one item, as in the edition's positions)
lines = []
with open(os.path.join(CV, '5441', 'transcription.txt'), encoding='utf-8') as f:
    for raw in f:
        raw = raw.rstrip('\n')
        if not raw or raw.startswith('#'):
            continue
        label, body = raw.split('\t', 1)
        items = []
        for m in re.finditer(r'CLEAR\{(.*?)\}|(\S+)', body):
            if m.group(1) is not None:
                items.append({'clear': m.group(1)})
            else:
                items.append({'t': m.group(2)})
        lines.append({'n': label, 'items': items})

# attach decoded values (from our own decoder output)
vals = {}
for ln in dec['lines']:
    for g in ln['groups']:
        vals.setdefault(ln['line'], []).append(g)
for ln in lines:
    gs = iter(vals.get(ln['n'], []))
    for it in ln['items']:
        if 't' in it:
            g = next(gs)
            assert g['tok'] == it['t'], (g, it)
            it['v'] = g['val']
            it['k'] = g['kind']

# words from the edition's word ledger
words = []
for r in tsv(os.path.join(CV, '5441', 'words.tsv')):
    word, loc, groups, status = r[0], r[1], r[2], r[3]
    a, b = loc.split('–')
    words.append({'w': word, 'a': a, 'b': b, 'g': groups, 's': status})

opus_diffs = dec['transcription_diffs']
js = open(os.path.join(HERE, 'cipher1635.js'), encoding='utf-8').read()

DATA = {
    'lines': lines, 'words': words, 'alpha': alpha, 'nomen': nomen,
    'brackx_disagree': brx['disagree'], 'brackx_agree': len(brx['agree']),
    'brackx_absent': len(brx['absent']), 'opus_diffs': opus_diffs,
    'counts': {k: dec[k] for k in ('cipher_groups_valued', 'null_groups', 'unknown_groups', 'total_groups',
                                   'transcription_agree', 'transcription_diff', 'distinct_signs_used')},
    'used': sorted(dec['used'].keys()),
}

tpl = open(os.path.join(HERE, 'template.html'), encoding='utf-8').read()
html = tpl.replace('/*__DATA__*/', 'const DATA = ' + json.dumps(DATA, ensure_ascii=False) + ';') \
          .replace('/*__CIPHERJS__*/', js)
for k, v in DATA['counts'].items():
    html = html.replace('{{' + k + '}}', str(v))
html = html.replace('{{brackx_agree}}', str(DATA['brackx_agree'])) \
           .replace('{{brackx_compared}}', str(DATA['brackx_agree'] + len(DATA['brackx_disagree']))) \
           .replace('{{brackx_absent}}', str(DATA['brackx_absent'])) \
           .replace('{{n_nomen}}', str(len(nomen))).replace('{{n_alpha}}', str(len(alpha)))
open(os.path.join(ROOT, 'index.html'), 'w', encoding='utf-8').write(html)
print('wrote index.html', len(html), 'bytes')
