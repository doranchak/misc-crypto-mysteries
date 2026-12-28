"""Build the glyph-level transcription (tokens + boxes in the 180-degree-rotated photo).
Boxes come from pencil-stroke runs (work/runs.py -> results/runs.json); a few glyphs
touching each other were split by hand, and glyphs hidden under the printed text were
placed by hand (marked hidden)."""
import json, numpy as np
runs = json.load(open('results/runs.json'))
# glyph id -> (display, plaintext letter)
GLYPHS = {
 'pa': (')', 'A'), 'pl': ('+', 'D'), 'eq': ('=', 'E'), 'tb': ('\u2261', 'F'),
 's2': ('//', 'G'), 's3': ('///', 'H'), 'od': ('\u2299', 'I'), 'K': ('L', 'K'),
 'lb': ('\u228F', 'L'), 'rb': ('\u2290', 'N'), 'sv': ('\u2142', 'N'), 'ga': ('\u0393', 'O'),
 'V': ('V', 'P'), 'pe': ('\u22A5', 'R'), 'J': ('\u230B', 'S'), 'ca': ('\u2229', 'T'),
 'U': ('U', 'U'), 'I': ('I', 'V'), 'sq': ('\u25A1', 'W'), 'O': ('O', 'Y'),
}
PUNCT = {'x': ('\u00D7', ' '), '.': ('.', '.'), ',': (',', ','), '?': ('?', '?'), "'": ("'", "'"), ':-': (':-', ':-')}
R = lambda L, *idx: (min(runs[str(L)][i][0] for i in idx), max(runs[str(L)][i][2] for i in idx))
# each entry: (glyph id, (x0, x1)[, flag])
spec = {
1: [('pl',R(1,0)),('eq',(286,343)),('pa',(349,400)),('pe',(406,537)),('x',R(1,2)),('lb',R(1,3)),('O',R(1,4)),
    ('sv',R(1,5)),('s2',R(1,6,7)),('lb',(1271,1386)),('eq',(1395,1470)),(':-',(1474,1609))],
2: [('sq',R(2,0)),('s3',R(2,1,2)),('O',R(2,3)),('x',R(2,4)),('pl',R(2,5)),('od',R(2,6)),('pl',R(2,7)),('sv',(1493,1563)),
    ("'",(1565,1590)),('ca',(1592,1670)),('x',R(2,9)),('O',R(2,10)),('ga',R(2,11)),('U',R(2,12)),('x',R(2,13)),('J',R(2,14)),
    ('ca',R(2,15)),('pa',R(2,16)),('O',R(2,17)),('x',R(2,18)),('pa',R(2,19)),('ca',R(2,20)),('x',R(2,21))],
3: [('ca',R(3,0)),('s3',R(3,1,2,3)),('eq',R(3,4)),('x',R(3,5)),('V',R(3,6)),('s3',R(3,7,8,9),'corr'),('ga',R(3,10)),('sv',R(3,11)),
    ('eq',R(3,12)),('x',R(3,13)),('O',R(3,14)),('eq',R(3,15)),('J',R(3,16)),('ca',R(3,17)),('eq',R(3,18)),('pe',R(3,19)),
    ('pl',R(3,20,21)),('pa',R(3,22)),('O',R(3,23)),('x',R(3,24))],
4: [('eq',R(4,1)),('I',R(4,2)),('eq',R(4,3)),('rb',R(4,4),'var'),('od',R(4,5)),('sv',R(4,7)),('s2',R(4,8)),('?',R(4,9)),('x',R(4,10)),
    ('od',R(4,11)),('x',R(4,12)),('sq',R(4,13)),('pa',R(4,14)),('sv',(2088,2178),'hidden'),('ca',R(4,17)),('eq',R(4,18)),
    ('pl',R(4,19)),('x',R(4,20)),('ca',R(4,21)),('ga',R(4,22))],
5: [('ca',(339,430)),('pa',(438,501)),('lb',R(5,2)),('K',R(5,3)),('x',R(5,4)),('ca',R(5,5)),('ga',(1203,1290)),('x',(1292,1378)),
    ('O',R(5,7)),('ga',R(5,8)),('U',R(5,9)),('.',R(5,10))],
6: [('sq',R(6,1)),('eq',R(6,2)),('x',R(6,3)),('sq',(771,874)),('pa',(877,950)),('od',R(6,5)),('ca',R(6,6)),('eq',R(6,7)),
    ('pl',R(6,8)),('x',R(6,9)),('tb',R(6,10)),('ga',R(6,11)),('pe',(1960,2060),'hidden'),('x',R(6,13))],
7: [('O',R(7,1)),('ga',R(7,2)),('U',R(7,3)),('x',R(7,4)),('ca',R(7,5)),('ga',R(7,6)),('x',R(7,7)),('s2',R(7,8)),
    ('ga',(1423,1490)),('x',(1492,1552)),('sq',R(7,10)),('pa',R(7,11)),('lb',R(7,12)),('K',(1950,2050),'hidden'),
    ('od',R(7,16),'hidden'),('sv',R(7,17)),('s2',R(7,18)),('x',R(7,19))],
8: [('sq',R(8,1)),('od',R(8,2)),('ca',R(8,3)),('s3',R(8,4)),('x',R(8,5)),('U',R(8,6)),('J',R(8,7)),('.',R(8,8))],
9: [('sq',R(9,1)),('eq',R(9,2)),('x',R(9,3)),('ca',R(9,4)),('od',R(9,5)),('pe',R(9,6)),('eq',R(9,7)),('pl',R(9,8)),('x',R(9,9)),
    ('ca',R(9,10,11)),('ga',(1653,1717)),('x',(1722,1781)),('s2',R(9,13)),('eq',R(9,14)),('ca',(2083,2172),'hidden'),('x',R(9,17)),
    ('O',R(9,18)),('ga',(2488,2560),'hidden'),('U',(2655,2722)),('x',R(9,21))],
10:[('lb',(381,462)),('pa',(468,537)),('J',R(10,2)),('ca',R(10,3)),('x',R(10,4)),('sv',R(10,5)),('od',R(10,6)),('s2',R(10,7,8)),
    ('s3',R(10,9,10,11)),('ca',R(10,12)),('.',R(10,13)),('O',R(10,14)),('ga',R(10,15)),('U',R(10,16)),('pe',R(10,17)),
    ('J',R(10,18)),(',',R(10,19))],
11:[('eq',R(11,0)),('I',R(11,1)),('od',(2428,2500),'hidden?'),('eq',R(11,2)),('.',R(11,3))],
}
lines = []
for L, toks in spec.items():
    rr = runs[str(L)]
    tops = [r[1] for r in rr if r[2]-r[0] < 400]; bots = [r[3] for r in rr if r[2]-r[0] < 400]
    y0, y1 = int(np.percentile(tops, 15)) - 6, int(np.percentile(bots, 85)) + 6
    out = []
    for t in toks:
        gid, (a, b) = t[0], t[1]
        flag = t[2] if len(t) > 2 else ''
        if gid in GLYPHS:
            disp, pt = GLYPHS[gid]; kind = 'g'
        else:
            disp, pt = PUNCT[gid]; kind = 'p'
        out.append({'id': gid, 'disp': disp, 'pt': pt, 'kind': kind, 'box': [a-4, y0, b+4, y1], 'flag': flag})
    lines.append({'line': L, 'tokens': out})
json.dump({'glyphs': GLYPHS, 'punct': PUNCT, 'lines': lines}, open('results/transcription.json', 'w'), ensure_ascii=False, indent=0)
# plain-text transcription and decryption
with open('results/transcription.txt', 'w') as f:
    for l in lines:
        f.write(' '.join(t['disp'] for t in l['tokens']) + '\n')
with open('results/plaintext.txt', 'w') as f:
    for l in lines:
        toks = l['tokens']
        f.write(''.join(t['pt'] + (' ' if t['id'] in '.,' and i + 1 < len(toks) and toks[i+1]['kind'] == 'g' else '') for i, t in enumerate(toks)).rstrip() + '\n')
print(open('results/transcription.txt').read()); print(open('results/plaintext.txt').read())
