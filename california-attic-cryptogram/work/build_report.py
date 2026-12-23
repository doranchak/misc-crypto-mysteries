"""Build index.html from results/transcription.json + glyph boxes (run from anywhere).
python3 -I work/build_report.py"""
import os, sys, json, html as H
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, here)
root = os.path.normpath(os.path.join(here, '..'))
from glyph_boxes import GBOX
T = json.load(open(os.path.join(root, 'results', 'transcription.json'), encoding='utf-8'))

# stand-in characters used by the transcription, encoder and decoder (one code point each)
STAND = {'tick': 'ʹ', 'tri': 'Δ', 'hook': 'ƅ', 'gt': '>', 'gt2': '⋗', 'colon': ':', 'check': '√',
         'dash': '−', 'dot': '·', 'two': '2', 'bar': '|', 'i': 'i', 'caret': 'ʌ', 'u': 'u', 'circ': '○',
         'odot': '⊙', 'q': 'q', 'nine': '9', 'Rlat': 'ʀ', 'nine_gt': 'ℊ', 's': 'ɘ', 'x': 'x', 'star': '✱',
         'd': 'd', 'box': '▭', 'bslash': '\\', 'L': 'L', 'v': 'v', 'struck': '▒'}
glyphs = {}
for k, g in T['glyphs'].items():
    glyphs[k] = dict(s=STAND[k], v=g['val'], desc=g['desc'], n=g['count'],
                     img=[f'img/glyphs/{k}_{j}.jpg' for j in range(len(GBOX.get(k, [])))])
words = []
for j, w in enumerate(T['words']):
    words.append(dict(line=w['line'], word=w['word'], ids=w['ids'], box=w['box'], note=w['note'],
                      img=f'img/words/w{j:02d}.jpg'))
data = json.dumps(dict(glyphs=glyphs, words=words), ensure_ascii=False)

# plain transcription lines (stand-ins) for the static table
lines = {}
for w in words:
    lines.setdefault(w['line'], []).append(w)
def standin(w): return H.escape(''.join(STAND[g] for g in w['ids']))
def ids_txt(w): return ' '.join(w['ids'])
trows = []
for ln, ws in lines.items():
    trows.append('<tr><td class="n">%d</td><td class="si">%s</td><td class="mono small">%s</td><td class="pl">%s</td></tr>' % (
        ln, '&ensp;'.join(standin(w) for w in ws), ' &nbsp;/&nbsp; '.join(ids_txt(w) for w in ws),
        H.escape(' '.join(w['word'] for w in ws))))
TROWS = '\n'.join(trows)
TEXT_SI = '\n'.join('  '.join(standin(w) for w in ws) for ws in lines.values())

html = open(os.path.join(here, 'report_template.html'), encoding='utf-8').read()
html = html.replace('__DATA__', data).replace('__TROWS__', TROWS).replace('__TEXT_SI__', TEXT_SI)
open(os.path.join(root, 'index.html'), 'w', encoding='utf-8').write(html)
print('wrote index.html', len(html), 'bytes')
