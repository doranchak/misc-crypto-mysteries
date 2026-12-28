import functools, math, itertools
G=[l.split() for l in open('grid.txt')]
words=set(w.strip().upper() for w in open('/usr/share/dict/words') if 2<=len(w.strip())<=12 and w.strip().isalpha())
words|={'CONGRATS','YOU','DID','IT','WIN','WON','THE','AND','GG','HI','HELLO','OK','LOL'}
def segs(s):
    if not s: yield []; return
    if s[0]!='0':
        yield from ([s[0]]+r for r in segs(s[1:]))
        if len(s)>=2 and 10<=int(s[:2])<=26:
            yield from ([s[:2]]+r for r in segs(s[2:]))
def wordscore(t):
    # max coverage by dictionary words (DP)
    n=len(t); best=[0]*(n+1)
    for i in range(1,n+1):
        best[i]=best[i-1]
        for j in range(max(0,i-12),i-1):
            if t[j:i] in words: best[i]=max(best[i],best[j]+(i-j)**2)
    return best[n]
lines={}
for i,r in enumerate(G): lines[f'row{i+1}']=''.join(r)
for j in range(13): lines[f'col{j+1}']=''.join(G[i][j] for i in range(14))
for name,s in list(lines.items()):
    lines[name+'rev']=s[::-1]
for name,s in lines.items():
    if 'X' in s: continue
    allsegs=list(segs(s))
    if not allsegs: print(name,s,'no valid seg'); continue
    scored=sorted(((wordscore(''.join(chr(64+int(x)) for x in sg)),''.join(chr(64+int(x)) for x in sg),'-'.join(sg)) for sg in allsegs),reverse=True)
    print(name,s,len(allsegs),scored[:3])
