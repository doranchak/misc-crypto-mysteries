#!/opt/homebrew/bin/python3.11
"""Derive the per-row key tables from the transcription + plaintext, decode literally, list slips, score with the LM."""
import sys, json, numpy as np; sys.path.insert(0,'.')
from collections import defaultdict, Counter
from tr import toks, GLYPH
PT="HEY EVERYONE | I TOOK SOME INSPIRATION FROM VINEGRE SQUARE WHEN MAKING THIS | HAPPY DECODING | THERE ARE ONE HUNDRED FOUR UNIQUE CHARACTERS"
plain=[c for c in PT if c.isalpha()]
ROW='aabc'   # position-in-4-cycle -> row; cycle restarts after every '||'
items=[];pos=0;k=0;ws=1
for t in toks:
    if t=='|': ws=1; continue
    if t=='||': ws=1; pos=0; continue
    items.append(dict(sym=t,row=ROW[pos%4],cyc=pos,ws=ws,plain=plain[k])); pos+=1; k+=1; ws=0
tab=defaultdict(lambda: defaultdict(Counter))
for it in items: tab[it['row']][it['sym']][it['plain']]+=1
key={r:{s:c.most_common(1)[0][0] for s,c in d.items()} for r,d in tab.items()}
# letter -> symbols per row
inv={r:defaultdict(list) for r in key}
for r,d in tab.items():
    for s,c in d.items():
        for L,n in c.items(): inv[r][L].append((s,n))
slips=[]
for i,it in enumerate(items):
    lit=key[it['row']][it['sym']]
    it['literal']=lit
    if lit!=it['plain']: slips.append((i,it['sym'],it['row'],it['plain'],lit))
# letters with 2 symbols in same row
multi={r:{L:v for L,v in d.items() if len(v)>1} for r,d in inv.items()}
words=[];cur=''
for it in items:
    if it['ws'] and cur: words.append(cur); cur=''
    cur+=it['literal']
words.append(cur)
literal=' '.join(words)
out=dict(row_of_cycle_position=ROW, key={r:dict(sorted(v.items(),key=lambda x:x[1])) for r,v in key.items()},
         letter_to_symbols={r:{L:v for L,v in sorted(d.items())} for r,d in inv.items()},
         slips=slips, letters_with_two_symbols=multi, literal=literal, plaintext=PT.replace(' |',''), glyph=GLYPH)
json.dump(out,open('../results/key_table.json','w'),indent=1,ensure_ascii=False)
open('../results/plaintext.txt','w').write(PT.replace(' | ','\n')+'\n')
print('literal :',literal)
print('slips   :',slips)
print('2-symbol letters:',multi)
# LM score
LM=np.fromfile('lm4.bin',dtype=np.float32)
def sc(s):
    v=[26]+[26 if c==' ' else ord(c)-65 for c in s]+[26]
    return float(sum(LM[((v[i]*27+v[i+1])*27+v[i+2])*27+v[i+3]] for i in range(len(v)-3)))
print('LM intended plaintext %.1f, literal reading %.1f'%(sc(PT.replace(' |','')),sc(literal)))
