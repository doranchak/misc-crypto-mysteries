# Decode Clue #1 with the 2012 Trover "Hest" key: each letter = (lines, crescents, circles) and ends on a solid symbol.
import json, sys, itertools, os
here = os.path.dirname(os.path.abspath(__file__))
T = json.load(open(os.path.join(here, '..', 'results', 'transcription.json')))
KEY = {  # (L, C, O) -> letters/digits, "Updated Alphabet" (Mark13 / vandiverr43, tweleve.org July 2012)
 (0,1,2): 'C', (0,2,0): 'O0', (0,2,2): 'S', (0,2,3): '3', (0,3,1): '69', (0,4,0): '8',
 (1,0,2): 'I1', (1,1,2): 'DJPQ', (1,2,2): 'B', (2,0,3): 'LTV', (2,0,4): 'X',
 (2,1,3): 'RU2', (2,1,4): 'G5', (3,0,3): 'AY4', (3,0,4): 'FHKNZ7', (4,0,5): 'EMW'}
words = set(w.strip().upper() for w in open('/usr/share/dict/words') if w.strip().isalpha())
out = []
tot = {'L':0,'C':0,'O':0,'sym':0,'filled':0}
for li, line in enumerate(T['lines'], 1):
    groups, cur = [], []
    for t in line['tokens']:
        cur.append(t); tot['sym'] += 1; tot['filled'] += t['f']
        for k in 'LCO': tot[k] += t[k]
        if t['f']:
            groups.append(cur); cur = []
    assert not cur, 'line %d: trailing symbols without a solid terminator' % li
    cands = []
    for g in groups:
        sig = tuple(sum(t[k] for t in g) for k in 'LCO')
        c = KEY.get(sig, '?')
        cands.append(c)
        out.append('line %d  %-60s L%d C%d O%d -> %s' % (li, ' '.join(t['code'] for t in g), *sig, c))
    letters = [''.join(ch for ch in c if ch.isalpha()) for c in cands]
    combos = [''.join(p) for p in itertools.product(*letters)]
    hits = [w for w in combos if w in words]
    out.append('line %d: %d letter groups, %d candidate strings, dictionary words: %s' % (li, len(groups), len(combos), ', '.join(hits) or '-'))
    out.append('')
out.append('totals: %(sym)d symbols, %(filled)d solid (= letters), %(L)d straight strokes, %(C)d crescents, %(O)d circles' % tot)
open(os.path.join(here, '..', 'results', 'decode_clue1.txt'), 'w').write('\n'.join(out) + '\n')
print('\n'.join(out))
