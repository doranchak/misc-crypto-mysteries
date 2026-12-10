import json,sys
d=json.load(open('cipher.json')); b=d['body']; glyphs=sorted(set(b)); gi={g:i for i,g in enumerate(glyphs)}
dels=[int(x) for x in sys.argv[1].split(',')]; spec=sys.argv[2]
s=[c for i,c in enumerate(b) if i not in dels]
P=len(spec); gm=[int(c,36) for c in spec]
open(f'del_{sys.argv[1]}.ids','w').write(' '.join(str(gi[c]) for c in s))
open(f'grpd_{spec}_{len(s)}.txt','w').write(' '.join(str(gm[i%P]) for i in range(len(s))))
print(len(s))
