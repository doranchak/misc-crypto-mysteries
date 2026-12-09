#!/usr/bin/env python3
"""Build index.html from template.html + work/data.json.
Pipeline: work/analyze.py -> work/segment.py -> work/build_assets.py -> build_report.py"""
import json, os

HERE = os.path.dirname(os.path.abspath(__file__))
data = json.load(open(os.path.join(HERE, 'work', 'data.json')))
out = open(os.path.join(HERE, 'template.html')).read()
out = out.replace('%%DATA%%', json.dumps(data, separators=(',', ':')))
assert '%%' not in out
open(os.path.join(HERE, 'index.html'), 'w').write(out)
print('index.html', len(out))
