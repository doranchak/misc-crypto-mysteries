"""Write polysolve inputs: ids (glyph 0..25) + groups (alphabet per position).
usage: mkpoly.py real GROUPSPEC  |  mkpoly.py ctl GROUPSPEC seed
GROUPSPEC like '01234567' (period = len, char = alphabet index)
ctl mode reads the book text from ../source/book.txt, which is not committed (copy it from the e-book first)."""
import json,random,re,sys
d=json.load(open('cipher.json')); b=d['body']
glyphs=sorted(set(b)); gi={g:i for i,g in enumerate(glyphs)}
mode,spec=sys.argv[1],sys.argv[2]; P=len(spec); gm=[int(c,36) for c in spec]
grp=[gm[i%P] for i in range(len(b))]
if mode=='real':
    open('real.ids','w').write(' '.join(str(gi[c]) for c in b)); open(f'grp_{spec}.txt','w').write(' '.join(map(str,grp)))
else:
    seed=int(sys.argv[3]); random.seed(seed)
    t=re.sub('[^A-Z]','',open('../source/book.txt',encoding='utf-8',errors='replace').read().upper())
    st=random.randrange(len(t)-2000); pt=t[st:st+len(b)]
    K=max(gm)+1; al=[random.sample(range(26),26) for _ in range(K)]
    open(f'ctl_{spec}_{seed}.ids','w').write(' '.join(str(al[grp[i]][ord(c)-65]) for i,c in enumerate(pt)))
    open(f'ctl_{spec}_{seed}.truth','w').write(pt.lower()); open(f'grp_{spec}.txt','w').write(' '.join(map(str,grp)))
