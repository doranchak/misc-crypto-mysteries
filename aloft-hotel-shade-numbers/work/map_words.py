"""Map each OCR word to its start index in the cyclic master sequence (k-mer voting),
then chain words into physical lines (same y, consistent master index at the same x)."""
import json, sys, collections
words = json.load(open(sys.argv[1])); M = open(sys.argv[2]).read().strip(); P = len(M)
MM = M + M + M
K = 10
idx = collections.defaultdict(list)
for i in range(P):
    idx[MM[i:i+K]].append(i)
mapped = []
for w in words:
    t = w['text']
    if len(t) < 14: continue
    votes = collections.Counter()
    for i in range(len(t) - K + 1):
        for j in idx.get(t[i:i+K], []): votes[(j - i) % P] += 1
    if not votes: continue
    o, v = votes.most_common(1)[0]
    if v < 3: continue
    ref = MM[o:o+len(t)]
    ham = sum(a != b for a, b in zip(t, ref))
    cw = w['width'] / len(t)
    w.update(off=o, votes=v, ham=ham, cw=cw, yc=w['top'] + w['height'] / 2,
             xr=w['left'] + w['width'])
    mapped.append(w)
print('mapped', len(mapped), 'of', len(words), file=sys.stderr)
# chain into lines
mapped.sort(key=lambda w: (w['yc'], w['left']))
parent = list(range(len(mapped)))
def find(a):
    while parent[a] != a: parent[a] = parent[parent[a]]; a = parent[a]
    return a
for a in range(len(mapped)):
    for b in range(a + 1, len(mapped)):
        A, B = mapped[a], mapped[b]
        if B['yc'] - A['yc'] > 40: break
        lo, hi = max(A['left'], B['left']), min(A['xr'], B['xr'])
        if hi - lo < 100: continue
        x = (lo + hi) / 2
        ia = A['off'] + (x - A['left']) / A['cw']; ib = B['off'] + (x - B['left']) / B['cw']
        d = (ia - ib) % P; d = min(d, P - d)
        if d < 2.5 and abs(A['yc'] - B['yc']) < 25: parent[find(b)] = find(a)
groups = collections.defaultdict(list)
for i, w in enumerate(mapped): groups[find(i)].append(w)
lines = []
for g in groups.values():
    g.sort(key=lambda w: w['left'])
    lines.append(dict(yc=sum(w['yc'] for w in g) / len(g), xmin=min(w['left'] for w in g),
                      xmax=max(w['xr'] for w in g), words=g))
lines.sort(key=lambda l: l['yc'])
json.dump(lines, open(sys.argv[3], 'w'), indent=0)
for n, l in enumerate(lines):
    g = l['words']
    # master index of first char of the leftmost word, last char of rightmost
    first = g[0]['off']; last = (g[-1]['off'] + len(g[-1]['text']) - 1) % P
    print(n, round(l['yc']), l['xmin'], l['xr'] if 'xr' in l else l['xmax'], len(g), 'start', first, 'end', last,
          'ham', sum(w['ham'] for w in g))
