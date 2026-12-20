#!/usr/bin/env python3
"""Copy results/solution.json into index.html (between /*DATA-START*/ and /*DATA-END*/)."""
import json, os, re
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sol = json.load(open(os.path.join(ROOT, 'results', 'solution.json')))
blob = json.dumps(sol, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/')
p = os.path.join(ROOT, 'index.html')
html = open(p, encoding='utf-8').read()
html, n = re.subn(r'/\*DATA-START\*/.*?/\*DATA-END\*/', lambda m: '/*DATA-START*/' + blob + '/*DATA-END*/', html, flags=re.S)
assert n == 1, n
open(p, 'w', encoding='utf-8').write(html)
print('injected', len(blob), 'bytes')
