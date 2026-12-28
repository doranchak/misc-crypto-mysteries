"""Compare each decoded word with the CMUdict pronunciations of its English reading.
Signs with a choice of ARPAbet values are expanded (w = EH|ER, · = AH, ψ = IY|IH, i = IH R|IY R|IH, e = EH R|EH, ⊖ = AO R|AO)."""
import sys, os, itertools, json, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import transcription as T, key as K
A = {'a':['L'],'T':['AY'],'K':['K'],'f':['S'],'z':['IH'],'c':['EY'],'L':['EY'],'J':['D'],'D':['AH'],'S':['Z'],'m':['W'],
     'p':['TH'],'w':['EH','ER'],'x':['T'],'Y':['IY','IH'],'d':['NG'],'U':['N'],'B':['B'],'b':['P'],'W':['OW'],'I':['UW','AH'],
     '3':['F'],'g':['G'],'l':['DH'],'9':['R'],'R':['M'],'Q':['AW'],'s':['AE'],'q':['AO R','AO'],'O':['AA','AO'],
     'i':['IH R','IY R','IH'],'e':['EH R','EH'],'j':['HH']}
P = {}
for line in open(sys.argv[1]):
    parts = line.split('#')[0].split()
    if not parts: continue
    w = re.sub(r'\(\d+\)$', '', parts[0])
    P.setdefault(w, []).append(' '.join(p.rstrip('012') for p in parts[1:]))
rows = []
for ln, gl in zip(T.LINES, K.GLOSS):
    for w, e in zip(ln.split(), gl):
        cands = {' '.join(c) for c in itertools.product(*[A[g] for g in w])}
        ok = sorted(cands & set(P[e]))
        rows.append({'cipher': T.pretty(w), 'ipa': ''.join(K.KEY[g][0] for g in w), 'word': e, 'cmu': P[e], 'exact': bool(ok)})
n = sum(r['exact'] for r in rows)
print(f'{n}/{len(rows)} words equal a CMUdict pronunciation of the reading')
for r in rows:
    if not r['exact']: print('  differs:', r['word'], '/' + r['ipa'] + '/', 'CMU:', ' | '.join(r['cmu']))
json.dump(rows, open('results/cmu_check.json', 'w'), indent=1, ensure_ascii=False)
