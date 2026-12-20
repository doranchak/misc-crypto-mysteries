# Compare the zip (layer-1) isopsephy number stream with the layer-2 plaintext arranged boustrophedon by clause.
# Lines (alternately forward / reversed) were found by reading the zip letters; this script checks the fit.
import sys, re, json, unicodedata, difflib
plain = open(sys.argv[1], encoding='utf-8').read()
ztxt = open(sys.argv[2], encoding='utf-8').read()
MORSE = {'—————': '0', '·————': '1', '··———': '2', '···——': '3', '····—': '4', '·····': '5', '—····': '6', '——···': '7', '———··': '8', '————·': '9'}
VAL = dict(zip('αβγδεϛζηθικλμνξοπϙρστυφχψωϡ', [1,2,3,4,5,6,7,8,9,10,20,30,40,50,60,70,80,90,100,200,300,400,500,600,700,800,900]))
INV = {v: k for k, v in VAL.items()}
def letters(t):
    t = unicodedata.normalize('NFD', t)
    t = ''.join(c for c in t if unicodedata.category(c) != 'Mn').lower().replace('ς', 'σ')
    return ''.join(c for c in t if c in VAL)
# zip tokens -> numbers
toks = re.findall(r'[0-9A-F]+|[·—]+(?::[·—]+)*', ztxt)
znums = []
for tk in toks:
    if tk[0] in '·—': znums.append(('M', int(''.join(MORSE[d] for d in tk.split(':'))), tk))
    else:
        s = tk
        while s:
            w = 3 if len(s) % 2 == 1 else 2
            znums.append(('H', int(s[:w], 16), s[:w])); s = s[w:]
# clause lines of the plaintext (split points chosen by reading the zip letter stream)
cuts = ['ἓξ ἀδιασπάστους', 'παρὰ δὲ τῷ', 'ἑσπερίας Μεδιολανίτιδος', 'θηριοτρόφον', 'ὄνομα ἐδόθη', 'ὑφάσμασι', 'δόρατι']
lines = []; rest = plain
for c in cuts:
    i = rest.index(c); lines.append(rest[:i]); rest = rest[i:]
lines.append(rest)
seq = ''
for k, l in enumerate(lines):
    L = letters(l); seq += L if k % 2 == 0 else L[::-1]
zl = ''.join(INV.get(v, '?') for _, v, _ in znums)
sm = difflib.SequenceMatcher(None, seq, zl, autojunk=False)
eq = sum(b.size for b in sm.get_matching_blocks())
print('lines:', [(('->' if k % 2 == 0 else '<-'), letters(l)) for k, l in enumerate(lines)])
print('expected letters', len(seq), 'zip letters', len(zl), 'matched', eq)
diffs = []
for op, i1, i2, j1, j2 in sm.get_opcodes():
    if op != 'equal':
        diffs.append({'op': op, 'expected': seq[i1:i2], 'exp_vals': [VAL[c] for c in seq[i1:i2]], 'zip': zl[j1:j2],
                      'zip_tokens': [f'{k}:{t}={v}' for k, v, t in znums[j1:j2]], 'pos': j1})
for d in diffs: print(d['op'], d['expected'], d['exp_vals'], '->', d['zip'], d['zip_tokens'])
json.dump({'boustro_expected': seq, 'zip_letters': zl, 'diffs': diffs, 'lines': lines,
           'tokens': [[k, v, t] for k, v, t in znums]}, open(sys.argv[3], 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
