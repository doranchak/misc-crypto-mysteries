#!/usr/bin/env python3
"""Build ../index.html from report_template.html (run decode.py first)."""
import json, os
HERE = os.path.dirname(os.path.abspath(__file__))
R = lambda *p: os.path.join(HERE, '..', *p)
tpl = open(os.path.join(HERE, 'report_template.html')).read()
js = lambda s: json.dumps(s, ensure_ascii=False).replace('</', '<\\/')
out = (tpl.replace('{{STYLE}}', open(os.path.join(HERE, 'base_style.css')).read())
          .replace('{{NS_JSON}}', js(open(R('src', 'ns7ew88_body.txt')).read()))
          .replace('{{NZ_JSON}}', js(open(R('src', 'nzl7517_body.txt')).read())))
assert '{{' not in out
open(R('index.html'), 'w').write(out)
print('wrote index.html', len(out))
