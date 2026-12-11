"""Encipher Goethe's words with the key and compare with the written cipher; list every slip."""
import sys, os, json, difflib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from key import enc, dec, ATTESTED
from words import W
from collections import Counter
rows=[]; slips=0; letters=0; use=Counter()
for line,ct,pt,x0,x1,kind in W:
    if kind!='s': rows.append(dict(line=line,ct=ct,pt=pt,kind=kind)); continue
    p=pt.strip('-')
    exp=enc(p)
    sm=difflib.SequenceMatcher(a=exp.lower(),b=ct.lower(),autojunk=False)
    ops=[o for o in sm.get_opcodes() if o[0]!='equal']
    n=sum(max(i2-i1,j2-j1) for _,i1,i2,j1,j2 in ops)
    slips+=n; letters+=len(p)
    for a,b in zip(p.lower(),exp.lower()): use[a]+=1
    rows.append(dict(line=line,ct=ct,pt=pt,kind=kind,expected=exp,decoded=dec(ct),ops=ops,slips=n))
for r in rows:
    if r['kind']=='s':
        print(f"{r['line']} {r['ct']:<12} {r['expected']:<12} {r['decoded']:<12} {r['pt']:<12} {'' if not r['slips'] else 'SLIP '+str(r['ops'])}")
    else:
        print(f"{r['line']} {r['ct']:<12} {'(code)':<12} {'':<12} {r['pt']}")
print(f'substituted letters {letters}, slips {slips} ({100*slips/letters:.1f}%)')
print('plain-letter counts:', ' '.join(f'{k}{v}' for k,v in sorted(use.items())))
out=os.path.join(os.path.dirname(__file__),'..','results','alignment.json')
json.dump(dict(rows=rows,letters=letters,slips=slips,plain_counts=use),open(out,'w'),ensure_ascii=False,indent=1)
