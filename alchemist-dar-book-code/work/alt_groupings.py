# Dead-end check: other ways of cutting the clue into letters (solid symbol starts a letter; right-to-left).
import json, os
here = os.path.dirname(os.path.abspath(__file__))
T = json.load(open(os.path.join(here, '..', 'results', 'transcription.json')))
KEY = {(0,1,2):'C',(0,2,0):'O',(0,2,2):'S',(0,2,3):'3',(0,3,1):'6',(0,4,0):'8',(1,0,2):'I',(1,1,2):'D',(1,2,2):'B',
       (2,0,3):'L',(2,0,4):'X',(2,1,3):'R',(2,1,4):'G',(3,0,3):'A',(3,0,4):'H',(4,0,5):'E'}
def run(tokens, mode):
    groups, cur = [], []
    for t in tokens:
        if mode == 'start' and t['f'] and cur:
            groups.append(cur); cur = []
        cur.append(t)
        if mode == 'end' and t['f']:
            groups.append(cur); cur = []
    if cur: groups.append(cur)
    sigs = [tuple(sum(t[k] for t in g) for k in 'LCO') for g in groups]
    return sum(s in KEY for s in sigs), len(sigs)
for mode in ['end', 'start']:
    for rev in [False, True]:
        ok = tot = 0
        for line in T['lines']:
            toks = line['tokens'][::-1] if rev else line['tokens']
            a, b = run(toks, mode); ok += a; tot += b
        print('solid symbol %-5s a letter, %s: %d of %d groups are valid letter signatures' % (mode, 'right-to-left' if rev else 'left-to-right', ok, tot))
