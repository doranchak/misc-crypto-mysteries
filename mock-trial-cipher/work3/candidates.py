# For unclear words: list dictionary words compatible with the drawn glyphs, allowing the writer's
# known confusions (open triangles r/s/v/w interchange; filled triangles t/p/q/u/y/x/z interchange).
import re,sys,collections
S={'R':'ace','L':'bd','m':'m','T':'tpquyxz','O':'rsvw','i':'i','h':'h','g':'g','f':'f','o':'o','n':'n','l':'l','k':'k','W':'w','a':'a'}
words=set(w.strip().lower() for w in open('/usr/share/dict/words') if w.strip().isalpha())
freq={}
for line in open('work2/vocab.txt'):
    p=line.split()
    if p: freq[p[0].lower()]=int(p[1]) if len(p)>1 and p[1].isdigit() else 1
pats={
 'l18 w2 ↘⇒◀⇒⇐':'mRTRL','l18 w3 ⇒⇐⇐':'RLL','l18 w3+g ⇒⇐⇐→':'RLLg','l18 ◀↑⇒▶':'ThRT',
 'l19 ▽⇒↓⇐':'ORiL','l22 ▷⇒▽◀':'ORОT'.replace('О','O'),'l24 ?↕→△':'.ogO','l25 ⇒△⇒⇒↗△':'ROR' 'Rk' 'O','l25 ◀⇒△↗△':'TROkO',
 'l26 ↘⇒◀':'mRT','l26 ↓⇒◀':'iRT','l26 ⊔↓▽⇒':'WiOR','l26 ▷⇒⇐⇒':'ORLR','l26 △↑⇒⇒▲':'OhRRT','l26 △↑⇒▲':'OhRT','l25 ◀1':'T.',
}
for name,p in pats.items():
    rx='^'+''.join('['+S[c]+']' if c in S else '.' for c in p)+'$'
    hits=sorted((w for w in words|set(freq) if re.match(rx,w)),key=lambda w:-freq.get(w,0))
    print(f'{name:22s} {rx:40s} {", ".join(hits[:25])}')
