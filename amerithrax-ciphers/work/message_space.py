from itertools import combinations
import json
# A/T characters in reading order (Brokaw / NY Post letter text)
SEQ=[('T','THIS'),('T','NEXT'),('T','TAKE'),('A','TAKE'),('A','PENACILIN'),
     ('A','DEATH L3'),('T','DEATH L3'),('T','TO L3'),('A','AMERICA #1'),('A','AMERICA #2'),
     ('A','DEATH L4'),('T','DEATH L4'),('T','TO L4'),('A','ISRAEL'),
     ('A','ALLAH #1'),('A','ALLAH #2'),('A','GREAT'),('T','GREAT')]
FBI=[0,1,2,4,5,7,12,14,17]
CODE={'TTT':('F','Phenylalanine'),'TTA':('L','Leucine'),'TAT':('Y','Tyrosine'),
      'TAA':('*','Stop'),'ATT':('I','Isoleucine'),'ATA':('I','Isoleucine'),
      'AAT':('N','Asparagine'),'AAA':('K','Lysine')}
def read(idx):
    s=''.join(SEQ[i][0] for i in idx)
    cod=[s[0:3],s[3:6],s[6:9]]
    one=''.join(CODE[c][0] for c in cod)
    ini=''.join(CODE[c][1][0] for c in cod)
    return s,cod,one,ini
print('FBI selection ->', read(FBI))
words=set()
for p in ('/usr/share/dict/words',):
    try:
        for w in open(p):
            w=w.strip().upper()
            if len(w)==3 and w.isalpha(): words.add(w)
    except FileNotFoundError: pass
print('3-letter dictionary words loaded:',len(words))
tot=0; hit_ini=0; hit_one=0; found=set(); stops=0
for c in combinations(range(18),9):
    s,cod,one,ini=read(c); tot+=1
    if '*' in one: stops+=1
    if ini in words: hit_ini+=1; found.add(ini)
    if one in words: hit_one+=1
print(f'total ways to pick 9 of the 18 A/T glyphs: {tot}')
print(f'  giving an English word under NAME-INITIAL reading: {hit_ini} ({100*hit_ini/tot:.1f}%)')
print(f'  giving an English word under SINGLE-LETTER reading: {hit_one} ({100*hit_one/tot:.1f}%)')
print(f'  containing a STOP codon: {stops} ({100*stops/tot:.1f}%)')
print('  distinct words reachable (name-initial):', ' '.join(sorted(found)))
# distinct outputs overall
outs_ini={}; outs_one={}
for c in combinations(range(18),9):
    s,cod,one,ini=read(c)
    outs_ini[ini]=outs_ini.get(ini,0)+1; outs_one[one]=outs_one.get(one,0)+1
print('  distinct name-initial outputs:',len(outs_ini),' distinct single-letter outputs:',len(outs_one))
print('  PAT reachable in %d of %d selections (%.1f%%)' % (outs_ini.get('PAT',0),tot,100*outs_ini.get('PAT',0)/tot))
print('  FNY reachable in %d of %d selections (%.1f%%)' % (outs_one.get('FNY',0),tot,100*outs_one.get('FNY',0)/tot))
json.dump(dict(total=tot,hit_ini=hit_ini,hit_one=hit_one,stops=stops,
               words=sorted(found),pat=outs_ini.get('PAT',0),fny=outs_one.get('FNY',0),
               n_ini=len(outs_ini),n_one=len(outs_one)),open('space.json','w'),indent=1)
