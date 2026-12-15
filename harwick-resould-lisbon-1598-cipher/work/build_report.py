"""Build index.html for the Harwick/Resould 1598 report from the results files.
Usage (from the report folder):  python3 -I work/build_report.py
Inputs : results/harwick_letters.json, results/focus_counts.tsv, results/cipher_vocabulary.tsv
Output : index.html
"""
import json, os, csv, html

letters = json.load(open(os.path.join('results', 'harwick_letters.json')))
focus = {r['date']: r for r in csv.DictReader(open(os.path.join('results', 'focus_counts.tsv')), delimiter='\t')}
for L in letters:
    f = focus[L['date']]
    L['ks_i'], L['ks_r'] = int(f['KingOfSpain_italic']), int(f['KingOfSpain_roman'])
    L['fe_i'], L['fe_r'] = int(f['Ferrol_italic']), int(f['Ferrol_roman'])
    L.pop('raw_ocr_runs', None)
vocab = [r for r in csv.DictReader(open(os.path.join('results', 'cipher_vocabulary.tsv')), delimiter='\t')]

LETTERS_JSON = json.dumps(letters, ensure_ascii=False).replace('</', '<\\/')
VOCAB_JSON = json.dumps(vocab, ensure_ascii=False).replace('</', '<\\/')
for s in (LETTERS_JSON, VOCAB_JSON):
    assert '{{' not in s and '{%' not in s

# summary rows for the static sibling table
def note_class(n):
    if 'UNDECIPHERED' in n:
        return 'tag neg'
    if 'deciphered' in n or 'similar' in n:
        return 'tag pos'
    return 'tag'
rows = []
for L in letters:
    tgt = ' class="target"' if L['date'].startswith('1598-04-21') else ''
    rows.append('<tr%s><td class="mono">%s</td><td class="num">%s</td><td>%s</td><td><span class="%s">%s</span></td>'
                '<td class="num">%d</td><td class="num">%s</td><td class="num">%s</td></tr>' % (
                    tgt, html.escape(L['date']), html.escape(L['pages']), html.escape(L['shelfmark']),
                    note_class(L['editor_note']), html.escape(L['editor_note']), len(L['cipher_words']),
                    ('%d / %d' % (L['ks_i'], L['ks_r'])) if (L['ks_i'] or L['ks_r']) else '&ndash;',
                    ('%d / %d' % (L['fe_i'], L['fe_r'])) if (L['fe_i'] or L['fe_r']) else '&ndash;'))
SIB_ROWS = '\n'.join(rows)

TEMPLATE = open(os.path.join('work', 'report_template.html'), encoding='utf-8').read()
out = (TEMPLATE.replace('@@LETTERS_JSON@@', LETTERS_JSON)
               .replace('@@VOCAB_JSON@@', VOCAB_JSON)
               .replace('@@SIB_ROWS@@', SIB_ROWS)
               .replace('@@N_VOCAB@@', str(len(vocab))))
assert '{{' not in out and '{%' not in out, 'Liquid-unsafe sequence'
open('index.html', 'w', encoding='utf-8').write(out)
print('index.html', len(out), 'bytes')
