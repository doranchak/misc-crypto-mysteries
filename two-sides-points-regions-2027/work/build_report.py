"""Build ../index.html from template.html + arrangement.js + results/terms.json + results/multipoints_n10.json."""
import json, os
H = os.path.dirname(os.path.abspath(__file__))
P = lambda *a: os.path.join(H, *a)
t = open(P('template.html'), encoding='utf-8').read()
eng = open(P('arrangement.js'), encoding='utf-8').read()
terms = json.load(open(P('..', 'results', 'terms.json')))
mp10 = json.load(open(P('..', 'results', 'multipoints_n10.json')))
for e in mp10:
    e['chords'] = [list(c) for c in e['chords']]
out = (t.replace('/*__ENGINE__*/', eng)
        .replace('/*__TERMS__*/null', json.dumps(terms, separators=(',', ':')))
        .replace('/*__MP10__*/null', json.dumps(mp10, separators=(',', ':'), ensure_ascii=False)))
assert '__ENGINE__' not in out and '__TERMS__' not in out and '__MP10__' not in out
open(P('..', 'index.html'), 'w', encoding='utf-8').write(out)
print('index.html', len(out), 'bytes')
