import json, sys, collections, base64
sys.path.insert(0, 'work')
from chain import caesar, dec_to_chars, b64_lenient
d = json.load(open(sys.argv[1]))['lines']
for i, l in enumerate(d):
    if l['text'] is None: print('empty line at', i)
toks = ' '.join(l['text'] or '?' for l in d).split()
print('tokens', len(toks), collections.Counter(toks).most_common(12))
# group into 4s at best phase
G = {('26', '13', '22', '20'): ' ', ('1', '17', '24', '20'): '1', ('1', '17', '20', '20'): '0'}
best = None
for ph in range(4):
    gs = [tuple(toks[k:k + 4]) for k in range(ph, len(toks) - 3, 4)]
    good = sum(g in G for g in gs)
    if best is None or good > best[0]: best = (good, ph, gs)
good, ph, gs = best
print('phase', ph, 'groups', len(gs), 'valid', good)
bad = [(k, g) for k, g in enumerate(gs) if g not in G]
print('invalid groups', len(bad), bad[:12])
L3 = ''.join(G.get(g, '?') for g in gs)
print('L3 head', L3[:120])
words = L3.split(' ')
print('group lengths', collections.Counter(len(w) for w in words).most_common())
L4 = ''.join(chr(int(w, 2)) if w and set(w) <= set('01') else '?' for w in words)
print('L4 head', L4[:120])
print('L4 len', len(L4))
json.dump(dict(toks=toks, L3=L3, L4=L4), open(sys.argv[2], 'w'))
