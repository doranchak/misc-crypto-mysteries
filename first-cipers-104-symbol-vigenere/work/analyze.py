#!/opt/homebrew/bin/python3.11
"""Align transcription with the recovered plaintext and tabulate symbol use per letter vs position."""
import sys; sys.path.insert(0,'.')
from tr import toks
from collections import defaultdict
PT="HEY EVERYONE | I TOOK SOME INSPIRATION FROM VINEGRE SQUARE WHEN MAKING THIS | HAPPY DECODING | THERE ARE ONE HUNDRED FOUR UNIQUE CHARACTERS"
plain=[c for c in PT if c.isalpha()]
glyph=[t for t in toks if t not in ('|','||')]
assert len(plain)==len(glyph),(len(plain),len(glyph))
# words check
cw=[];cur=[]
for t in toks:
    if t in('|','||'): cw.append(len(cur)); cur=[]
    else: cur.append(t)
cw.append(len(cur))
pw=[len(w) for w in PT.replace('|',' ').split()]
print('word lengths match:', cw==pw)
rel=[];r=0;sent=[];si=0;wpos=[];
for t in toks:
    if t=='||': r=0; si+=1; continue
    if t=='|': continue
    rel.append(r); sent.append(si); r+=1
by=defaultdict(list)
for i,(p,g) in enumerate(zip(plain,glyph)): by[p].append((g,i,rel[i]))
for p in sorted(by):
    print(p, ' '.join(f"{g}@{i}/r{r}m{r%4}" for g,i,r in by[p]))
# symbol -> letters
sl=defaultdict(set)
for p,g in zip(plain,glyph): sl[g].add(p)
print('symbols with >1 letter:', {g:v for g,v in sl.items() if len(v)>1})
