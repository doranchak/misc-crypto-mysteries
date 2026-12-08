"""Build ../index.html from template.html + ../results.json + sweep_summary.json.
Run analyze.py first.   python3 build_report.py
"""
import json, os

HERE = os.path.dirname(os.path.abspath(__file__))
res = json.load(open(os.path.join(HERE, '..', 'results.json')))
res['sweep'] = json.load(open(os.path.join(HERE, 'sweep_summary.json')))
tpl = open(os.path.join(HERE, 'template.html')).read()
assert '/*DATA*/null' in tpl
html = tpl.replace('/*DATA*/null', json.dumps(res, ensure_ascii=False))
open(os.path.join(HERE, '..', 'index.html'), 'w').write(html)
print('wrote index.html', len(html), 'bytes')
