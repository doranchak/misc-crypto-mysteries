import re, sys, unicodedata, difflib
sys.path.insert(0, sys.argv[1])
from parse_tr import parse, letters
P = {p['page']: p for p in parse(sys.argv[2])}
F = {}; cur=None
for line in open(sys.argv[3], encoding='utf-8'):
    line=line.rstrip('\n')
    if line.startswith('#') or not line.strip(): continue
    m=re.match(r'=== (p\d\d)', line)
    if m: cur=m.group(1); F[cur]=''; continue
    F[cur]+=line+' '
def cipher_side(t):
    t=re.sub(r'\[[^\]]*\]','',t)            # supplied letters: not in cipher
    t=re.sub(r'<([^|>]*)\|[^>]*>',r'\1',t)  # cipher spelling
    t=t.replace('{','').replace('}','')
    t=t.replace('Ꭿ','g')
    out=''
    for ch in t:
        d=unicodedata.normalize('NFD',ch)[0]
        if d.isalpha(): out+=d.lower()
        elif ch=='&': out+='&'
    return out
bad=0
for pg in sorted(P):
    a=''.join(letters(l['text']) for l in P[pg]['lines'])
    b=cipher_side(F.get(pg,''))
    if a!=b:
        bad+=1
        sm=difflib.SequenceMatcher(None,a,b,autojunk=False)
        for op,i1,i2,j1,j2 in sm.get_opcodes():
            if op!='equal': print(pg, op, repr(a[max(0,i1-6):i2+6]), '->', repr(b[max(0,j1-6):j2+6]))
print('pages differing:', bad, 'of', len(P))
