"""classify.py: per-notice token statistics for all 936 transcriptions.
For every alphabetic token (heading/signature excluded) decide: full French word, abbreviation
(prefix of a common French word), or 'foreign' (not a prefix of any lexicon word). Digit groups are counted apart.
Writes results/classify.tsv: idx date sig ntok nword nabbr nforeign ndig frac_plain foreign_tokens."""
import sys, os, re, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from screen import load_trans, clean
from unicodedata import normalize
lex = {}
for l in open('data/lexicon_fr.tsv'):
    w, b, f = l.rstrip('\n').split('\t'); lex[w] = int(b) + 3 * int(f)
words = {w for w, c in lex.items() if c >= 2}
pref = set()
for w in words:
    if lex[w] >= 3:
        for i in range(1, len(w) + 1): pref.add(w[:i])
def kind(t):
    if t in words: return 'w'
    if t in pref: return 'a'
    return 'f'
rows = load_trans(); out = []
for i in sorted(rows):
    r = rows[i]; t = clean(r['text']).lower()
    # drop heading: tokens equal to the signature at start
    toks = re.findall(r"[a-z0-9']+", t.replace("'", ' '))
    sig = r['sig'].lower()
    if toks and sig and toks[0] == sig: toks = toks[1:]
    al = [x for x in toks if x.isalpha()]; dg = [x for x in toks if not x.isalpha()]
    k = [kind(x) for x in al]
    nw, na, nf = k.count('w'), k.count('a'), k.count('f')
    long = [x for x in al if len(x) >= 3]; lf = [x for x in long if kind(x) == 'f']
    fp = 1 - len(lf) / len(long) if long else 0
    out.append((i, r['date'], r['sig'], len(toks), nw, na, nf, len(dg), round(fp, 2), ' '.join(lf)[:200]))
with open('results/classify.tsv', 'w') as f:
    f.write('#idx\tdate\tsig\tntok\tnword\tnabbr\tnforeign\tndig\tfrac_plain3\tforeign3\n')
    for o in out: f.write('\t'.join(map(str, o)) + '\n')
print(len(out))
