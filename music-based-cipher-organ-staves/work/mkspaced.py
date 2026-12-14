"""Streams with a fixed space symbol between groups (beats) for the 27-letter spaced solver.
Space symbol id = 0 and is pinned to '_' via -fix 0=_."""
import json, random, sys
S = json.load(open('results/seq.json'))
defs = {
 'sp': lambda x: (x['s'], x['p']),
 'cueacc_sp': lambda x: ('C', x['acc']) if x['cue'] else (x['s'], x['p']),
 'midi': lambda x: x['midi'],
 'pc': lambda x: x['midi'] % 12,
 'step': lambda x: x['name'][0],
 'stepacc': lambda x: (x['name'][0], x['acc']),
 'p': lambda x: x['p'],
 'p_alter': lambda x: (x['p'], x['acc'] if x['acc'] in ('sharp','flat') else 'n'),
}
def build(seq_syms, last_flags):
    lab = {'SPACE': 0}; ids = []
    for t, last in zip(seq_syms, last_flags):
        if t not in lab: lab[t] = len(lab)
        ids.append(lab[t])
        if last: ids.append(0)
    return ids[:-1], len(lab)
for k, f in defs.items():
    syms = [f(x) for x in S]; lasts = [x['last'] for x in S]
    ids, n = build(syms, lasts)
    if n <= 27:
        open('results/spaced_%s.txt' % k, 'w').write(' '.join(map(str, ids)) + '\n')
        for r in range(3):
            random.seed(r); sh = syms[:]; random.shuffle(sh)
            ids2, _ = build(sh, lasts)
            open('results/spaced_%s_null%d.txt' % (k, r), 'w').write(' '.join(map(str, ids2)) + '\n')
    print(k, n - 1, 'symbols + space')
# control: English with same word lengths? use a real sentence
pt = 'HI ALL I MADE THIS LITTLE ORGAN PIECE AND HID A MESSAGE IN IT GOOD LUCK TO ANYONE WHO TRIES TO READ IT'
lab = {' ': 0}; ids = []
for ch in pt:
    if ch not in lab: lab[ch] = len(lab)
    ids.append(lab[ch])
open('results/spaced_control.txt', 'w').write(' '.join(map(str, ids)) + '\n')
