"""Page 1 was first transcribed on the Reddit copy of the photo (../original.jpg, 1075x721;
transcription.txt + glyphs.json).  The PDF's page 1 (../page1.png) is the same photo at 1.554x.
This maps the line bands (-> p1.txt) and every verified glyph span (-> p1_spans.json) into
page1.png coordinates, using an ORB + RANSAC similarity fit (median error 0.9 px)."""
import json
S, TX, TY = 1.55408149, -201.291579, 29.7280941
fx = lambda x: S * x + TX; fy = lambda y: S * y + TY
HEADER = ['# Page 1 (page1.png).  Lines are listed in READING ORDER.',
          '# Format: NAME dir band from to : tokens',
          '# dir r = row (left->right; band = y0-y1; from/to = x range); dir c = column (top->bottom; band = x0-x1; from/to = y range)',
          '# Tokens are the plaintext letter of each glyph; variants: T2 = star-shaped T, M0 = M without its arch,',
          '# E* = E squeezed into the next glyph, | = vertical divider, - = horizontal divider, , = comma,',
          '# # = blacked-out or scribbled-over glyph, @ = closing doodle.',
          '# Page 1 glyph spans come from the first transcription of the Reddit copy (p1_spans.json, made by p1_from_reddit.py).',
          '# scale 1.554']
out, dirs = list(HEADER), {}
for l in open('transcription.txt'):
    if l.startswith('#') or ':' not in l: continue
    head, toks = l.split(':', 1)
    name, d, band, rng = head.split(); dirs[name] = d
    b0, b1 = map(int, band.split('-')); r0, r1 = map(int, rng.split('-'))
    nb, nr = ((fy(b0), fy(b1)), (fx(r0), fx(r1))) if d == 'r' else ((fx(b0), fx(b1)), (fy(r0), fy(r1)))
    out.append(f'{name} {d} {round(nb[0])}-{round(nb[1])} {round(nr[0])}-{round(nr[1])} :{toks.rstrip()}')
open('p1.txt', 'w').write('\n'.join(out) + '\n')
sp = {}
for g in json.load(open('glyphs.json')):
    f = fx if dirs[g['line']] == 'r' else fy
    sp.setdefault(g['line'], []).append([round(f(g['span'][0])), round(f(g['span'][1]))])
json.dump(sp, open('p1_spans.json', 'w'))
