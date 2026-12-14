"""Write symbol-id streams for several symbol hypotheses + a planted control."""
import json, sys, random
S = json.load(open('results/seq.json'))
H = {
 'sp':      lambda x: (x['s'], x['p']),
 'cueacc_sp': lambda x: ('C', x['acc']) if x['cue'] else (x['s'], x['p']),
 'cueacc_spalt': lambda x: ('C', x['acc']) if x['cue'] else (x['s'], x['p'], x['acc'] if x['acc'] in ('sharp','flat') else 'n'),
 'midi':    lambda x: x['midi'],
 'name':    lambda x: x['name'],
 'cueacc_midi': lambda x: ('C', x['acc']) if x['cue'] else x['midi'],
 'cueacc_name': lambda x: ('C', x['acc']) if x['cue'] else x['name'],
}
for k, f in H.items():
    lab = {}; ids = []
    for x in S:
        t = f(x)
        if t not in lab: lab[t] = len(lab)
        ids.append(lab[t])
    open('results/cip_%s.txt' % k, 'w').write(' '.join(map(str, ids)) + '\n')
    print(k, len(lab), 'symbols')
# planted control: 81-letter English, monoalphabetic
pt = 'IHAVEHIDDENAMESSAGEINSIDETHISPIECEFORORGANANDYOUWILLNEEDALOTOFPATIENCETOREADITALL'[:81]
lab = {}; ids = []
for ch in pt:
    if ch not in lab: lab[ch] = len(lab)
    ids.append(lab[ch])
open('results/cip_control.txt', 'w').write(' '.join(map(str, ids)) + '\n')
print('control', len(pt), len(lab))
