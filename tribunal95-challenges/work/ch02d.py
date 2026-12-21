import sys
sys.path.insert(0, sys.argv[1])
from morse import MORSE
t = open(sys.argv[2]).read()
blocks = [l.strip() for l in t.split('\n') if l.startswith('    ') and l.strip()]
M = ' '.join(blocks[1:])
# represent stream as list of (char, depth) where depth None = still morse symbol char
stream = [(c, None) for c in M]
def step(stream, lvl):
    # rebuild string of unresolved; tokens separated by ' ' ; words by ' / '
    s = stream
    # split into tokens by spaces (keeping track); a token is a maximal run of non-space items
    toks = []; cur = []
    for it in s:
        if it[0] == ' ' and it[1] is None:
            if cur: toks.append(cur); cur = []
        else: cur.append(it)
    if cur: toks.append(cur)
    # now tokens; '/' tokens are word separators
    out = []
    first = True
    for tk in toks:
        if len(tk) == 1 and tk[0] == ('/', None):
            out.append((' ', None)); continue  # word sep -> space at next level
        if all(c[1] is None and c[0] in '.-' for c in tk):
            ch = MORSE.get(''.join(c[0] for c in tk), '#')
            out.append((ch, lvl if ch not in '.-/' else None))
        else:
            out.extend(tk)   # already resolved letters
    return out
for lvl in range(1, 6):
    stream = step(stream, lvl)
res = [(c,d) for c,d in stream if c != ' ']
print(''.join(c for c,d in res))
print(''.join(str(d) if d else '?' for c,d in res))
