"""Normalise downloaded Gutenberg books into one cased ASCII corpus (single spaces)."""
import sys, re, glob, os
src, out = sys.argv[1], sys.argv[2]
rep = {'‘': "'", '’': "'", '“': '"', '”': '"', '—': ' - ', '–': '-', '…': '...', '﻿': ''}
parts = []
for f in sorted(glob.glob(os.path.join(src, '*.txt'))):
    t = open(f, encoding='utf-8', errors='replace').read()
    a = t.find('*** START'); b = t.find('*** END')
    if a >= 0: t = t[t.find('\n', a) + 1:]
    if b >= 0: t = t[:b]
    for k, v in rep.items(): t = t.replace(k, v)
    t = t.replace('_', '')
    t = ''.join(ch if 32 <= ord(ch) < 127 else ' ' for ch in t.replace('\n', ' ').replace('\r', ' ').replace('\t', ' '))
    t = re.sub(r' +', ' ', t)
    parts.append(t)
open(out, 'w').write(' '.join(parts))
print(sum(len(p) for p in parts))
