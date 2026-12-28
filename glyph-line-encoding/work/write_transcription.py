"""Write the final transcription (per colour, per glyph: mid level, end level, line type) and the decode table."""
import sys, json
sys.path.insert(0, __file__.rsplit('/', 1)[0])
import render as R
st = json.load(open(sys.argv[1]))['state']
ng = len(st['mid'][0])
pos = R.layout(ng)
TN = ['solid', 'double', 'dashed', 'dotted']
lines = ['# Glyph Line Encoding (r/codes 98ob9q) - transcription of the Reddit image',
         '# one line per colour; each glyph = 3 digits: mid level, end level, line type',
         '# levels 0 (top) .. 3 (bottom); types 0 solid, 1 double, 2 dashed, 3 dotted',
         '# glyphs 0-24 = image row 1, 25-49 = row 2, ... 225-243 = row 10; start values of colour i = (i,i,i)', '']
for c, name in enumerate(['R red', 'B blue', 'Y yellow', 'G green']):
    cells = [f"{st['mid'][c][g]}{st['end'][c][g]}{st['typ'][c][g]}" for g in range(ng)]
    rows = [' '.join(cells[i:i + 25]) for i in range(0, ng, 25)]
    lines.append(f'{name}:')
    lines += ['  ' + r for r in rows]
open(sys.argv[2], 'w').write('\n'.join(lines) + '\n')
# per character table
txt = R.decode(st)
prev = [[i, i, i] for i in range(4)]
rows = []
for g in range(ng):
    for c in range(4):
        v = [st['mid'][c][g], st['end'][c][g], st['typ'][c][g]]
        a, b, t = [(v[k] - prev[c][k] - 1) % 4 for k in range(3)]
        rows.append({'n': 4 * g + c, 'glyph': g, 'row': pos[g][1] // 110, 'colour': R.COLS[c],
                     'start': prev[c][1], 'mid': v[0], 'end': v[1], 'type': v[2], 'a': a, 'b': b, 't': t,
                     'code': 16 * t + 4 * a + b, 'char': chr(32 + 16 * t + 4 * a + b)})
        prev[c] = v
json.dump(rows, open(sys.argv[3], 'w'))
print(len(rows), txt[:60])
