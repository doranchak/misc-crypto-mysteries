"""Build index.html from work/report_template.html + results/*.json.
Run after decode_qr.py, solve.py and wordbank.py:
    /opt/homebrew/bin/python3.11 -I work/build_report.py
"""
import json, os
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
R = lambda n: json.load(open(os.path.join(ROOT, 'results', n)))
t = open(os.path.join(HERE, 'report_template.html')).read()
t = t.replace('__DATA__', json.dumps(R('solution.json'), separators=(',', ':')))
t = t.replace('__BANK__', json.dumps(R('wordbank.json'), separators=(',', ':')))
t = t.replace('__MODS__', json.dumps(R('qr_modules.json')['rows'], separators=(',', ':')))
open(os.path.join(ROOT, 'index.html'), 'w').write(t)
print('wrote index.html', len(t), 'bytes')
