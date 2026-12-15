"""vigall.py: periodic Vigenère search (vig.py, periods 1-6, 25/26 letters) on the non-French tokens of each
unsolved notice with >= 15 such letters. Writes results/vigall.tsv: idx date sig n period alpha score/char key plain."""
import sys, os, re, subprocess
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from screen import load_trans, clean
lex = {}
for l in open('data/lexicon_fr.tsv'):
    w, b, f = l.rstrip('\n').split('\t'); lex[w] = int(b) + 3 * int(f)
R = load_trans(); out = []
for i in sorted(R):
    t = clean(R[i]['text']).lower()
    toks = [w for w in re.findall(r"[a-z]+", t) if len(w) >= 3 and lex.get(w, 0) < 3]
    s = ' '.join(toks)
    n = sum(len(w) for w in toks)
    if n < 15: continue
    for al in ('25', '26'):
        r = subprocess.run(['python3', 'work/vig.py', '--alpha', al, '--pmin', '1', '--pmax', '6', '--show', '1', s], capture_output=True, text=True).stdout
        for line in r.splitlines():
            m = re.match(r'p=(\d+) score/char=(-?[\d.]+) key=(\[[^\]]*\])\s+(.*)', line)
            if m: out.append((i, R[i]['date'], R[i]['sig'], n, int(m.group(1)), al, float(m.group(2)), m.group(3), m.group(4)[:90]))
with open('results/vigall.tsv', 'w') as f:
    for o in out: f.write('\t'.join(map(str, o)) + '\n')
print(len(out))
