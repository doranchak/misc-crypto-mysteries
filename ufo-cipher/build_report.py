#!/usr/bin/env python3
"""Build index.html from template.html + work/data.json + results/scramble_stats.json.
Pipeline: work/segment.py -> work/glyphcut.py -> work/build_assets.py -> work/montage.py -> build_report.py"""
import json, os
HERE = os.path.dirname(os.path.abspath(__file__))
data = json.load(open(os.path.join(HERE, 'work', 'data.json')))
scr = json.load(open(os.path.join(HERE, 'results', 'scramble_stats.json')))
out = open(os.path.join(HERE, 'template.html')).read()
out = out.replace('%%DATA%%', json.dumps(data, separators=(',', ':'))).replace('%%SCR%%', json.dumps(scr))
assert '%%' not in out
open(os.path.join(HERE, 'index.html'), 'w').write(out)
print('index.html', len(out))
