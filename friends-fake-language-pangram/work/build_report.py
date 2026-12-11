"""Build index.html from work/template.html + results/glyphs_with_files.json.
usage: python3.11 -I work/build_report.py <folder>"""
import sys, os, json
root = sys.argv[1]
spec = json.load(open(os.path.join(root, 'results/glyphs_with_files.json')))
BASE = {1: 258, 2: 366, 3: 480, 4: 598}   # writing line (foot of the letters) per text line, source px
glyphs = []
for g in spec['glyphs']:
    x0, y0, x1, y1 = g['tight']
    glyphs.append({
        'L': g['letter'], 'kind': g.get('kind', 'letter'), 'line': g['line'], 'word': g['word'],
        'file': g['file'], 'box': g['box'], 'tight': g['tight'],
        'w': x1 - x0, 'h': y1 - y0, 'drop': y1 - BASE[g['line']], 'shape': g['shape'],
    })
tpl = open(os.path.join(root, 'work/template.html')).read()
html = tpl.replace('/*GLYPHS*/[]', json.dumps(glyphs, ensure_ascii=False))
open(os.path.join(root, 'index.html'), 'w').write(html)
# plain-text outputs
letters = [g for g in glyphs if g['kind'] == 'letter']
lines = {}
for g in glyphs:
    if g['kind'] == 'marker': continue
    lines.setdefault(g['line'], []).append(g)
txt = []
for ln, gl in sorted(lines.items()):
    s, prev = '', None
    for g in gl:
        if prev is not None and g['word'] != prev: s += ' '
        s += g['L']; prev = g['word']
    txt.append(s)
open(os.path.join(root, 'results/plaintext.txt'), 'w').write('\n'.join(txt) + '\n')
seen = {}
for g in letters + [g for g in glyphs if g['kind'] == 'punct']:
    seen.setdefault(g['L'], []).append(g)
rows = ['letter\toccurrences\tglyph files\tshape']
for L in sorted(seen, key=lambda c: (c.lower() if c.isalpha() else '~', c)):
    gs = seen[L]
    rows.append('%s\t%d\t%s\t%s' % (L, len(gs), ' '.join(g['file'] for g in gs), gs[0]['shape']))
open(os.path.join(root, 'results/key_table.tsv'), 'w').write('\n'.join(rows) + '\n')
print('index.html written;', len(letters), 'letters,', len(seen), 'distinct signs')
print('\n'.join(txt))
