"""Normalise raw tesseract output to the 26-symbol cipher alphabet (0-8, a-h, j-n, p, r-t; o == 0).
Drops the heading token; maps look-alike capitals (T->7, S->5, O->0, I->1, Z->2, G->6, ...).
usage: python3.11 -I clean_ocr.py <ocr.tsv> <out.txt>"""
import sys
ALPH = '012345678abcdefghjklmnprst'
MAP = {'T':'7','S':'5','O':'0','o':'0','I':'1','Z':'2','G':'6','B':'b','E':'e','A':'a','R':'r','D':'d',
       'J':'j','F':'f','L':'l','H':'h','P':'p','N':'n','M':'m','C':'c','K':'k'}
out = []
for line in open(sys.argv[1]):
    name, _, txt = line.rstrip('\n').partition('\t')
    toks = txt.replace('/', ' ').replace('.', ' ').replace('-', ' ').split()
    if not toks: continue
    toks = toks[1:]                       # heading (U, D, YOU, 9 ...)
    words = []
    for t in toks:
        w = ''.join(MAP.get(c, c) for c in t)
        w = ''.join(c for c in w if c in ALPH)
        if w: words.append(w)
    out.append(name + '\t' + ' '.join(words))
open(sys.argv[2], 'w').write('\n'.join(out) + '\n')
print(len(out), sum(len(l.split('\t')[1].replace(' ', '')) for l in out), 'symbols')
