"""Writer's vocabulary from Müller/dnl plaintexts of the 166 'unique'-system notices:
visible (enciphered) form -> full word, with counts.  Then look up garbled groups of a notice
at edit distance <= 1 in cipher space.
usage: python3.11 -I vocab.py <mueller_unique_system_notices.json> <groups...>"""
import sys, json, re, collections, unicodedata
KEY = dict(zip('012345678abcdefghjklmnprst', 'lbfcdieamgpnkrtywvzxhjuoqs')); KEY['o'] = 'l'
INV = {v: k for k, v in KEY.items() if k != 'o'}
def strip(s):
    s = unicodedata.normalize('NFKD', s); return ''.join(c for c in s if not unicodedata.combining(c))
d = json.load(open(sys.argv[1]))
vis = collections.Counter(); full = collections.defaultdict(collections.Counter)
for date, img, t in d:
    t = t.split('chiffré')[0]
    t = re.sub(r'\(d[a-z/]*\)', ' ', t)
    t = t.split(' - ', 1)[-1]
    for tok in t.split():
        v = re.sub(r'\[[^\]]*\]', '', tok)
        v = strip(v).lower(); v = re.sub(r'[^a-z]', '', v)
        if not v: continue
        f = strip(tok.replace('[', '').replace(']', '')).lower(); f = re.sub(r"[^a-z'\-]", '', f)
        vis[v] += 1; full[v][f] += 1
json.dump({'visible': vis, 'full': {k: dict(v) for k, v in full.items()}}, open('../results/writer_vocab.json', 'w'), ensure_ascii=False, indent=0)
def enc(w): return ''.join(INV[c] for c in w)
def dec(g): return ''.join(KEY.get(c, '?') for c in g)
ALPH = '012345678abcdefghjklmnprst'
def nbrs(g):
    out = set()
    for i in range(len(g)):
        for c in ALPH: out.add(('sub', i, c, g[:i]+c+g[i+1:]))
        out.add(('del', i, '', g[:i]+g[i+1:]))
    for i in range(len(g)+1):
        for c in ALPH: out.add(('ins', i, c, g[:i]+c+g[i:]))
    return out
for g in sys.argv[2:]:
    g2 = g.replace('.', '')
    print(f'== {g}  -> {dec(g2)}  (as is: count {vis.get(dec(g2),0)} {dict(full.get(dec(g2),{}))})')
    hits = []
    for op, i, c, h in nbrs(g2):
        if not h: continue
        p = dec(h)
        if '?' in p: continue
        if vis.get(p, 0) > 0 and h != g2: hits.append((vis[p], op, i, c, h, p, dict(full[p].most_common(3))))
    for x in sorted(set((a, b, c, dd, e, f, json.dumps(gg)) for a, b, c, dd, e, f, gg in hits), reverse=True)[:12]: print('  ', x)
