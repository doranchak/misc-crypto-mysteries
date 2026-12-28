"""Trie DFS: 12-letter phrases (<= MAXW words from top-N list) whose letters repeat exactly like OFRBNINCDFBR."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
import math, sys
W = 'OFRBNINCDFBR'; MAXW = int(sys.argv[1]) if len(sys.argv) > 1 else 3; TOPN = int(sys.argv[2]) if len(sys.argv) > 2 else 30000
words = {}
for line in open(os.path.join(HERE, 'data', 'count_1w_top50k.txt')):
    w, c = line.split()
    if w.isalpha() and (len(w) > 1 or w in 'ai') and len(words) < TOPN: words[w.upper()] = math.log10(int(c))
trie = {}
for w in words:
    t = trie
    for ch in w: t = t.setdefault(ch, {})
    t['$'] = w
out = []
def dfs(i, node, mp, used, parts, cur):
    if '$' in node and len(parts) + 1 <= MAXW:
        w = node['$']
        if i == 12: out.append((sum(words[p] for p in parts + [w]) - 3.0 * (len(parts) + 1), ' '.join(parts + [w])))
        elif len(parts) + 1 < MAXW: dfs(i, trie, mp, used, parts + [w], '')
    if i == 12: return
    x = W[i]
    if x in mp:
        ch = mp[x]
        if ch in node: dfs(i + 1, node[ch], mp, used, parts, cur + ch)
    else:
        for ch, nxt in node.items():
            if ch == '$' or ch in used: continue
            mp[x] = ch; used.add(ch)
            dfs(i + 1, nxt, mp, used, parts, cur + ch)
            del mp[x]; used.discard(ch)
dfs(0, trie, {}, set(), [], '')
out.sort(reverse=True)
print(len(out), 'phrases')
for sc, p in out[:150]: print(round(sc, 1), p)
