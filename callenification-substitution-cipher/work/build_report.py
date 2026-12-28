"""Build index.html from work/template.html and the results/*.json files.

Run (from the report folder):  /opt/homebrew/bin/python3.11 -I work/build_report.py
"""
import json
import os
import sys
from collections import Counter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import ROWS_TXT, LETTERS, ROOT, HERE


def load(name):
    return json.load(open(os.path.join(ROOT, 'results', name)))


stats = load('stats.json')
hidden = load('hidden_layers.json')
for r in hidden:            # the page only needs scores, not the letter strings of each reading
    r.pop('text', None)
data = dict(
    rows=ROWS_TXT,
    stats=stats,
    solver=load('solver.json'),
    hmm=load('hmm_em.json'),
    hidden=hidden,
    toprow=' '.join(''.join(c for c, _ in Counter(r.replace('#', '')).most_common(3)) for r in ROWS_TXT),
    top11=' '.join(c for c, _ in Counter(LETTERS).most_common(11)),
)
blob = json.dumps(data, separators=(',', ':')).replace('</', '<\\/')
html = open(os.path.join(HERE, 'template.html'), encoding='utf-8').read().replace('/*__DATA__*/null', blob)
open(os.path.join(ROOT, 'index.html'), 'w', encoding='utf-8').write(html)
print('index.html', len(html), 'bytes')
