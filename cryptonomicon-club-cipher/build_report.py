#!/usr/bin/env python3
"""Build index.html from ciphertext.txt and results/ (redacted plaintexts, slips, lag data).
The key (copyrighted song lyrics) is deliberately not embedded anywhere in the page."""
import json, os
H = os.path.dirname(os.path.abspath(__file__))
rd = lambda p: open(os.path.join(H, p)).read()
DATA = dict(
    ct=rd('ciphertext.txt'),
    lit=rd('results/plaintext_literal.txt'),
    pt=rd('results/plaintext_intended.txt'),
    slips=json.loads(rd('results/slips.json')),
    lag=json.loads(rd('results/lag_coincidence.json')),
    per=931,
)
html = rd('template.html').replace('/*DATA*/null', json.dumps(DATA, ensure_ascii=False))
open(os.path.join(H, 'index.html'), 'w').write(html)
print('wrote index.html', len(html), 'bytes')
