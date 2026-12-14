"""Human-readable transcription + glyph inventory -> results/transcription.txt"""
import os, json
from collections import Counter
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
t = json.load(open(os.path.join(HERE, 'transcription.json')))
key = {k: v for k, v in json.load(open(os.path.join(HERE, 'key.json'))).items() if not k.startswith('_')}
dec = json.load(open(os.path.join(ROOT, 'results', 'decoded.json')))
L = []
L.append('Custom Symbol/Language Encryption (r/ciphers 1ykfhtp, u/Practical_Ad8823) - glyph transcription')
L.append('Source: img/r55b2elmrg7i1.jpeg (https://i.redd.it/r55b2elmrg7i1.jpeg). Glyph ids are arbitrary names (see inventory).')
L.append('Marks: [del ...] struck out by the writer, [ins ...] written above as the correction, {smudge} = not a character (OP).')
L.append('')
for nm in ['L1', 'L1c', 'L2', 'L3', 'L4', 'L5', 'L6']:
    out = []; dl = []; ins = []
    for g, idx, flag in t['lines'][nm]:
        if flag == 'del': dl.append(g); continue
        if dl: out.append('[del ' + ' '.join(dl) + ']'); dl = []
        if flag == 'ins': ins.append(g); continue
        if ins: out.append('[ins ' + ' '.join(ins) + ']'); ins = []
        out.append('{smudge}' if flag == 'smudge' else g)
    L.append(f'{nm:4s} ' + ' '.join(out))
L.append('')
L.append('Reading (G = word divider; line 1 and its wrapped continuation L1c form one lyric line):')
for d in dec:
    L.append(f"{d['line']:4s} " + ' | '.join(f"{' '.join(w)} = /{s}/ {g}" for w, s, g in zip(d['glyph_words'], d['sounds'], d['gloss'])))
L.append('')
cnt = Counter(g for nm in t['lines'] for g, idx, flag in t['lines'][nm] if flag in ('', 'ins'))
L.append('Glyph inventory (final reading, %d glyphs, %d types):' % (sum(cnt.values()), len(cnt)))
for g, c in cnt.most_common():
    L.append(f"  {g:3s} x{c:2d}  sound /{key[g]['sound']}/  shape: {key[g]['shape']}  e.g. {key[g]['eg']}")
open(os.path.join(ROOT, 'results', 'transcription.txt'), 'w').write('\n'.join(L) + '\n')
print('ok', sum(cnt.values()))
