"""Extract the verse text of FitzGerald's Rubaiyat, editions 1-5, into ../results/rubaiyat_ed{N}.txt
(one verse line per line, quatrains separated by blank lines).  Sources: ../src/rubaiyat/
(Gutenberg #246 for eds 1 and 5; Wikisource for eds 2-4)."""
import re, json, os
H = os.path.dirname(os.path.abspath(__file__)); S = os.path.join(H, '..', 'src', 'rubaiyat'); R = os.path.join(H, '..', 'results')
def quatrains_from(text):
    blocks, cur = [], []
    for ln in text.splitlines():
        s = ln.strip()
        if not s:
            if cur: blocks.append(cur); cur = []
            continue
        if re.fullmatch(r'[IVXLC]+\.?', s): 
            if cur: blocks.append(cur); cur = []
            continue
        cur.append(s)
    if cur: blocks.append(cur)
    return [b for b in blocks if len(b) == 4]
pg = open(os.path.join(S, 'pg246_fitzgerald_1st_5th.txt'), encoding='utf-8', errors='replace').read()
a = pg.index('\nFirst Edition\n\n'); b = pg.index('TAMAM SHUD.'); c = pg.index('\nFifth Edition\n', b); d = pg.index('TAMAM.', c)
eds = {1: pg[a:b], 5: pg[c:d]}
for e in (2, 3, 4):
    t = json.load(open(os.path.join(S, f'wikisource_{["","","2nd","3rd","4th"][e]}.json')))['parse']['wikitext']
    t = t[t.index('<poem>') + 6:]
    t = re.sub(r'</?poem>|\{\{[^}]*\}\}|\[\[[^\]|]*\|([^\]]*)\]\]', r'\1', t)
    eds[e] = t
for e, t in sorted(eds.items()):
    q = quatrains_from(t)
    with open(os.path.join(R, f'rubaiyat_ed{e}.txt'), 'w') as f:
        f.write('\n\n'.join('\n'.join(x) for x in q) + '\n')
    print('edition', e, 'quatrains', len(q))
