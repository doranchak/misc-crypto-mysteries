# Apply the recovered key to the OP's transcription in the 3-block reading order,
# split into sentences at '+', apply the die-face index key, and list cells that disagree with the plaintext.
# usage: python3 -I work/decode.py results/grid_op.json results/
import json,sys
rows=json.load(open(sys.argv[1])); rd=sys.argv[2]
norm=lambda t: 'Y' if t=='[Y]' else t
KEY={'[Ms]':'t','[Vv]':'h','[Je]':'e','K':'r','[Vh]':'i','S':'v','H':'l','G':'f','[Jn]':'w','[Os]':'a',
     'A':'y','D':'s','[Me]':'d','P':'o','L':'n','[Oe]':'c','T':'g','[Js]':'m','Y':'b','[On]':'u','F':'p'}
# reading order: rows 4-12 and 19-23 left->right, rows 14-17 right->left (0-based 13..16)
cells=[]
for i,r in enumerate(rows):
    cols=list(range(13))
    if 13<=i<=16: cols=cols[::-1]
    for c in cols:
        t=norm(r[c])
        if t!='B': cells.append((i+1,c+1,t))
sents=[[]]
for rc in cells:
    if rc[2]=='+': sents.append([])
    else: sents[-1].append(rc)
sents=[s for s in sents if s]
INTENDED=["the river left the way water always does","the stone did not chase","it only grew smoother in places it remembered being touched",
          "cold season came","the bed went dry","the stone stayed curved","in the shape of what had flowed around it"]
out=[]; anomalies=[]
for k,s in enumerate(sents,1):
    pt=''.join(KEY[t] for _,_,t in s); want=INTENDED[k-1].replace(' ','')
    out.append(f'S{k} ({len(s)}): {pt}')
    assert len(pt)==len(want)
    for j,(a,b) in enumerate(zip(pt,want)):
        if a!=b:
            r,c,t=s[j]; good=[x for x,v in KEY.items() if v==b][0]
            anomalies.append(f'sentence {k} letter {j+1}: row {r} col {c} transcribed {t} (= {a}), plaintext needs {b} = {good}')
open(rd+'/plaintext.txt','w').write('\n'.join(out)+'\n\nIntended reading:\n'+'\n'.join(INTENDED)+'\n')
open(rd+'/anomalies.txt','w').write('\n'.join(anomalies)+'\n')
dice=[(1,1,29),(2,2,17),(3,3,46),(4,4,4),(5,4,12),(6,6,20),(7,7,24)]
lines=[];word=''
for face,sn,pos in dice:
    s=sents[sn-1]; r,c,t=s[pos-1]; ch=INTENDED[sn-1].replace(' ','')[pos-1]; word+=ch
    lines.append(f'die {face}: sentence {sn} letter {pos} -> row {r} col {c} tile {t} -> {ch.upper()}')
lines.append('word: '+word.upper())
open(rd+'/dice.txt','w').write('\n'.join(lines)+'\n')
json.dump({'cells':cells,'sentences':[[list(x) for x in s] for s in sents],'key':KEY},open(rd+'/decoded_cells.json','w'))
print('\n'.join(out)); print('\n'.join(anomalies)); print('\n'.join(lines))
