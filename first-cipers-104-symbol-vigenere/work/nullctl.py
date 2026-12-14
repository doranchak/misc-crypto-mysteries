#!/opt/homebrew/bin/python3.11
"""Write the real data (final transcription) and N null controls for psolve (P=4, groups 0012, sentence restart).
Null = glyphs shuffled among positions of the same key group (keeps each alphabet's inventory and the word layout, destroys order)."""
import sys, random; sys.path.insert(0,'.')
from tr import toks
from prep_lib import items_from_toks, write
items=items_from_toks(toks)
write('../results/final_P4_0012.txt', items, 4, '0012')
grp=[];pos=0
for s,w in items:
    if s=='#': pos=0; grp.append(None); continue
    grp.append(int('0012'[pos%4])); pos+=1
for k in range(int(sys.argv[1])):
    rnd=random.Random(k); new=list(items)
    for g in (0,1,2):
        idx=[i for i,x in enumerate(grp) if x==g]; vals=[items[i][0] for i in idx]; rnd.shuffle(vals)
        for i,v in zip(idx,vals): new[i]=(v,items[i][1])
    write(f'../results/null/null_{k}.txt', new, 4, '0012')
