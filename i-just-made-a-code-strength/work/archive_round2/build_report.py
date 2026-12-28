"""Build index.html for r/codes 1g0c15g (round 2: full-resolution original supplied by the repo owner).
Usage: python3.11 -I work/build_report.py   (paths are relative to the puzzle folder)"""
import json, re, collections, os, sys, html
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import streams_orig as so
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
R = lambda p: os.path.join(ROOT, p)
J = lambda p: json.load(open(R(p)))
H = lambda x: html.escape(str(x))
f1 = lambda x: f'{x:.1f}'

T = J('results/transcription_orig_v1.json')
words_json = J('results/orig_words.json')
W = so.words(words_json, 'A')
flat = [s for w in W for s in w]; cnt = collections.Counter(flat)
first = {}
for i, s in enumerate(flat): first.setdefault(s, i)
order = sorted(cnt, key=lambda s: (-cnt[s], first[s]))
ALPH = 'ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz'
LABEL = {s: ALPH[i] for i, s in enumerate(order)}
PUNCT = {'[..*.]': '.', '[..o.]': '°'}
json.dump({'labels': LABEL, 'counts': dict(cnt), 'punct': PUNCT}, open(R('results/labels_orig_v1.json'), 'w'), indent=1)

lines = []
for li, seq in enumerate(T['lines'], 1):
    U = []
    for s in seq:
        u = {'k': s['k'], 'x': s['x'], 'Y': round(s['Y'], 1), 't': s['tok'], 'w': s['word']}
        if s['k'] == 'G': u['n'] = s['name']; u['d'] = s['dash']; u['dx'] = s['dashx']
        else: u['m'] = [[m[0], m[1][0], round(m[2], 1)] for m in s['marks']]; u['p'] = s['punct']
        U.append(u)
    lines.append(U)
DATA = {'S': T['S'], 'lines': lines, 'labels': LABEL, 'counts': dict(cnt), 'order': order, 'punct': PUNCT}

# labelled reading (A-mode words; punctuation shown)
def lab_line(seq):
    out = []; cur = ''; w = None
    for s in seq:
        if w is not None and s['word'] != w: out.append(cur); cur = ''
        w = s['word']; cur += PUNCT.get(s['tok'], LABEL.get(s['tok'], '?'))
    out.append(cur); return ' '.join(out)
labelled = '\n'.join(f'L{i}  ' + lab_line(seq) for i, seq in enumerate(T['lines'], 1))
open(R('results/transcription_orig_v1_labels.txt'), 'w').write(
    '# Reading A (every glyph and every mark column is one symbol), relabelled A..w by frequency; . and ° are the\n'
    '# low punctuation marks.  Labels are names only, not a decipherment.  Table: results/labels_orig_v1.json\n' + labelled + '\n')

# ---------- solver tables
v1, v2 = J('results/solver_orig_v1.json'), J('results/solver_orig_v2.json')
ab, ph, ph2, sg = J('results/solver_orig_abugida.json'), J('results/solver_orig_phonetic.json'), J('results/solver_orig_phonetic2.json'), J('results/solver_orig_segment.json')
def ctlstr(c):
    sc = [x['score'] for x in c]; ac = [x['acc'] for x in c]
    return f"{f1(max(sc))} … {f1(min(sc))} ({min(ac)*100:.0f}–{max(ac)*100:.0f}% recovered)"
DESC = {
  'A': 'every glyph (with its underline count) and every mark column is one symbol',
  'An': 'A without the two underline words (L2 w5, L4 w1)',
  'As': 'A, but a mark column reduced to which slots are filled (ring/dot/tick ignored)',
  'At': 'A, but a mark column reduced to the kinds of mark in it (slots ignored)',
  'Av': 'A with mark columns forced to vowels a e i o u y and glyphs to consonants',
  'Asv': 'As with slot patterns forced to vowels',
  'E': 'every single mark is a symbol, read top → middle → bottom',
  'Eb': 'as E, read bottom → top',
  'En': 'E without the two underline words',
  'Env': 'En with marks forced to vowels',
  'B': 'glyphs only (marks ignored)',
  'C': 'each mark column fused onto the glyph before it',
  'P': 'each mark column fused onto the glyph after it',
}
rows = []
for src, keys in ((v1, ['A', 'Av', 'E', 'B', 'C', 'P']), (v2, ['An', 'As', 'Asv', 'At', 'Eb', 'En', 'Env'])):
    for k in keys:
        r = src[k]
        rows.append((k, DESC[k], r['n'], r['types'], r['best'], f"{f1(max(r['nulls']))} … {f1(min(r['nulls']))}", ctlstr(r['controls'])))
rows.sort(key=lambda t: ['A', 'An', 'As', 'At', 'Av', 'Asv', 'E', 'Eb', 'En', 'Env', 'B', 'C', 'P'].index(t[0]))
orth_rows = ''.join(f'<tr><td class="mono">{H(a)}</td><td>{H(b)}</td><td class="n">{c}</td><td class="n">{d}</td>'
                    f'<td class="n"><b>{f1(e)}</b></td><td class="n">{e/c:.2f}</td><td class="n">{H(f)}</td><td class="n">{H(g) or "–"}</td></tr>'
                    for a, b, c, d, e, f, g in rows)
other = [
  ('Orthographic abugida', 'A: mark column → a vowel or vowel pair (ea, ou, ai, …), glyph → consonant or digraph (th, sh, ch, ng, …)', 'A', ab['A']['best'], 137, 'shuffled ' + f1(max(ab['A']['nulls'])), ''),
  ('Orthographic abugida', 'same, without the underline words', 'An', ab['An']['best'], 125, 'shuffled ' + f1(max(ab['An']['nulls'])), ''),
  ('Phonemic (CMUdict)', 'A: glyph → consonant phoneme, mark column → vowel phoneme (incl. diphthongs)', 'A', ph['A']['best'], 137, f"English {f1(ph['A']['control'])} on 107 phonemes", f"{ph['A']['control_acc']*100:.0f}%"),
  ('Phonemic (CMUdict)', 'same, without the underline words', 'An', ph['An']['best'], 125, f"English {f1(ph['An']['control'])} on 103 phonemes", f"{ph['An']['control_acc']*100:.0f}%"),
  ('Phonemic (CMUdict)', 'A with no consonant/vowel restriction', 'Af', ph['Af']['best'], 137, f"English {f1(ph['Af']['control'])} on 107 phonemes", ''),
  ('Naive phonetic spelling', 'E: each mark → a e i o u, diphthongs spelled as two vowels (I = a+i, now = a+u)', 'E', ph2['E']['best'], 162, f"English {f1(ph2['E']['control'])} on 162", f"{ph2['E']['control_acc']*100:.0f}%"),
  ('Naive phonetic spelling', 'same, read bottom → top', 'Eb', ph2['Eb']['best'], 162, f"English {f1(ph2['Eb']['control'])} on 162", f"{ph2['Eb']['control_acc']*100:.0f}%"),
  ('Naive phonetic spelling', 'E without the underline words', 'En', ph2['En']['best'], 150, f"English {f1(ph2['En']['control'])} on 150", f"{ph2['En']['control_acc']*100:.0f}%"),
  ('Naive phonetic spelling', 'A: mark column → one or two vowels', 'An', ph2['An']['best'], 125, f"English {f1(ph2['An']['control'])} on 125", f"{ph2['An']['control_acc']*100:.0f}%"),
]
other_rows = ''.join(f'<tr><td>{H(a)}</td><td>{H(b)}</td><td class="mono">{H(c)}</td><td class="n"><b>{f1(d)}</b></td><td class="n">{d/n:.2f}</td><td>{H(e)}</td><td class="n">{H(g) or "–"}</td></tr>'
                     for a, b, c, d, n, e, g in other)
seg_rows = ', '.join(f"{k} {f1(v['best'])} vs control {f1(v['control'])} ({v['control_acc']*100:.0f}%)" for k, v in sg.items())

trans_text = ''.join(l for l in open(R('results/transcription_orig_v1.txt')) if l.startswith('L'))
# thumbnail comparison numbers
tv = J('results/thumb_vs_orig.json')
g_ok = sum(x['ok'] for x in tv['glyphs']); g_n = len(tv['glyphs'])
mk = collections.Counter((m['kind'], m['found']) for m in tv['marks'])

page = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'report_template.html')).read()
rep = {
  '%%DATA%%': json.dumps(DATA, separators=(',', ':')),
  '%%TRANS%%': H(trans_text), '%%LABELLED%%': H(labelled),
  '%%ORTH_ROWS%%': orth_rows, '%%OTHER_ROWS%%': other_rows, '%%SEG%%': H(seg_rows),
  '%%G_OK%%': str(g_ok), '%%G_N%%': str(g_n),
  '%%RING_OK%%': str(mk[('ring', True)]), '%%DOT_OK%%': str(mk[('dot', True)]),
  '%%A_BEST%%': f1(v1['A']['best']), '%%A_CTL%%': ctlstr(v1['A']['controls']),
  '%%A_NULL%%': f"{f1(max(v1['A']['nulls']))} … {f1(min(v1['A']['nulls']))}",
}
for k, v in rep.items(): page = page.replace(k, v)
assert '%%' not in page, re.findall(r'%%\w+%%', page)
open(R('index.html'), 'w').write(page)
print('wrote index.html', len(page))
