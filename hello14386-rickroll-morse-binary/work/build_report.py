#!/usr/bin/env python3
"""Rebuild ../index.html from report_template.html and ../source/post.txt."""
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
lines = open(os.path.join(ROOT, 'source', 'post.txt'), encoding='utf-8').read().splitlines()
bins = [l.strip() for l in lines if re.fullmatch(r'[01 ]{50,}', l.strip())]
assert len(bins) == 2
html = open(os.path.join(HERE, 'report_template.html'), encoding='utf-8').read()
html = html.replace('__BIN1__', bins[0]).replace('__BIN2__', bins[1])
fu = open(os.path.join(HERE, 'followup.json'), encoding='utf-8').read()
html = html.replace('__FOLLOWUP__', fu)
with open(os.path.join(ROOT, 'index.html'), 'w', encoding='utf-8') as f:
    f.write(html)
print('wrote index.html', len(html), 'bytes')
