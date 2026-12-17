"""Level-1 ciphertexts from the raw post (indented code lines) + basic stats. Run from work/: python3 -I stats1.py ../src/post.json"""
import json,sys,collections
p=json.load(open(sys.argv[1]))['data'][0]['selftext']
import re
a=p.split('**Puzzle 1A**')[1].split('**Puzzle 1B**')[0]
a=''.join(l.strip() for l in a.split('\n') if l.startswith('    '))
a=a.replace(' ','')
b=p.split('**Puzzle 1B**')[1].split('**LEVEL 2**')[0]
b=''.join(l.strip() for l in b.split('\n') if l.startswith('    ')).replace(' ','')
for name,t in [('1A',a),('1B',b)]:
    print(name,len(t),t)
    c=collections.Counter(t)
    print(sorted(c.items(),key=lambda x:-x[1]))
    print('missing',[ch for ch in 'ABCDEFGHIJKLMNOPQRSTUVWXYZ' if ch not in c])
    n=len(t);ic=sum(v*(v-1) for v in c.values())/(n*(n-1));print('IC',ic*26)
    dd=[t[i:i+2] for i in range(0,n-1,2)]
    print('doubled digraphs (even split):',sum(1 for d in dd if d[0]==d[1]))
    print('double letters anywhere:',sum(1 for i in range(n-1) if t[i]==t[i+1]))
    open('../results/ct_%s.txt'%name,'w').write(t+'\n')
