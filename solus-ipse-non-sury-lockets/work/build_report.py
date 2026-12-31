"""Inline dotcode.js and results/medallions.json into index.html. Run: python3.11 -I work/build_report.py"""
import json, os
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
t = open(os.path.join(HERE, 'report_template.html'), encoding='utf-8').read()
js = open(os.path.join(ROOT, 'dotcode.js'), encoding='utf-8').read()
med = json.load(open(os.path.join(ROOT, 'results', 'medallions.json')))
t = t.replace('/*__DOTCODE_JS__*/', js).replace('/*__MED_JSON__*/', json.dumps(med, separators=(',', ':')))
open(os.path.join(ROOT, 'index.html'), 'w', encoding='utf-8').write(t)
print('wrote index.html', len(t))
