#!/usr/bin/env python3
"""Build index.html from template.html + work/data.json (made by work/build_assets.py)."""
import json, re, html

data = json.load(open('work/data.json'))
txt = open('source/declaration_pg1.txt').read()
seg = txt[txt.find('The unanimous'):txt.find('candid world.') + len('candid world.')]
paras = [re.sub(r'\s+', ' ', p).strip() for p in re.split(r'\n\s*\n', seg) if p.strip()]

def mark(p):
    p = html.escape(p)
    p = p.replace('hath shown', 'hath <span class="var" title="the cipher follows the engrossed spelling shewn (Gutenberg: shown)">shewn</span>')
    p = p.replace('it is their right, it is their duty',
                  '<del class="om" title="not in the cipher (eye-skip)">it is their right, </del>it is their duty')
    p = p.replace('will dictate', 'will dic<del class="om" title="missing in the cipher">t</del>ate')
    p = p.replace('that Governments long', 'that Gover<del class="om" title="missing in the cipher">n</del>ments long')
    p = p.replace('train of abuses', 'train o<span class="sub-e" title="written with glyph E6">f</span> abuses')
    p = p.replace('candid world.', 'candid world. <span class="extra" title="stray glyph N2">N</span>')
    return p

body = f'<p class="ttl">{mark(paras[0])}</p>' + ''.join(f'<p>{mark(p)}</p>' for p in paras[1:])
for needle in ('shewn', 'it is their right', 'dic<del', 'Gover<del', 'sub-e', 'extra'):
    assert needle in body, needle

SOLVE = [
    ['English control (Hubris text, same size)', 148.11],
    ['True plaintext, after solving', 148.35],
    ['Real glyphs, read backwards', 126.18],
    ['Real glyphs, page order', 114.96],
    ['Real glyphs, shuffled (best of 3)', 107.19],
]
out = open('template.html').read()
out = out.replace('%%PLAINTEXT%%', body)
out = out.replace('%%DATA%%', json.dumps(data, separators=(',', ':')))
out = out.replace('%%SOLVE%%', json.dumps(SOLVE))
assert '%%' not in out
open('index.html', 'w').write(out)
print('index.html', len(out))
