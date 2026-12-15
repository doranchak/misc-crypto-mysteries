"""screen_nosp.py: like screen.py but ignores word division: the non-French tokens of each notice are joined and
every library table (direct and inverse), Caesar and Atbash (25/26) is applied; the result is scored per letter with
the no-space French 4-gram LM. Catches notices whose cipher groups do not follow word breaks (R 1877/1879).
Writes results/screen_nosp.tsv (idx date sig score transform plain)."""
import sys, os, re, json
from array import array
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from screen import load_trans, clean, caesar, atbash, AL26, AL25
LM = array('f'); LM.frombytes(open('work/fr_fig_nosp.bin', 'rb').read())
lib = json.load(open('data/table_library.json'))
lex = {}
for l in open('data/lexicon_fr.tsv'):
    w, b, f = l.rstrip('\n').split('\t'); lex[w] = int(b) + 3 * int(f)
def score(s):
    A = B = C = 26; t = 0.0; n = 0
    for ch in s:
        d = ord(ch) - 97
        if not 0 <= d < 26: continue
        t += LM[((A*27+B)*27+C)*27+d]; A, B, C = B, C, d; n += 1
    return t / n if n else -99
T = []
for k, tb in enumerate(lib):
    m = {}; inv = {}
    for c, p in tb['pairs']:
        p = p.lower().split('/')[0]; c = c.lower()
        if len(c) == 1: m[c] = p if len(p) == 1 else ''
        if len(p) == 1 and len(c) == 1 and p not in inv: inv[p] = c
    T.append((f'T{k}', m)); T.append((f'T{k}i', inv))
for al, nm in ((AL26, '26'), (AL25, '25')):
    for k in range(1, len(al)): T.append((f'c{nm}-{k}', caesar(k, al)))
    for k in range(len(al)): T.append((f'a{nm}+{k}', atbash(k, al)))
R = load_trans(); out = []
for i in sorted(R):
    t = clean(R[i]['text']).lower()
    toks = [w for w in re.findall(r"[a-z0-9]+", t) if len(w) >= 3 and lex.get(w, 0) < 3 and not w.isdigit()]
    s = ''.join(toks)
    if len(s) < 12: continue
    best = []
    for nm, m in T:
        p = ''.join(m.get(c, '?') if (c.isalpha() or c in m) else '?' for c in s)
        if p.count('?') > len(p) * 0.15: continue
        best.append((score(p.replace('?', '')), nm, p))
    best.sort(reverse=True)
    if best: out.append((i, R[i]['date'], R[i]['sig'], round(best[0][0], 3), best[0][1], best[0][2][:90], len(s)))
out.sort(key=lambda r: -r[3])
with open('results/screen_nosp.tsv', 'w') as f:
    for o in out: f.write('\t'.join(map(str, o)) + '\n')
print(len(out))
