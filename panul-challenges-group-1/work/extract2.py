import json,sys,re,collections
p=json.load(open(sys.argv[1]))['data'][0]['selftext']
AL="abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789 .,;:'\"?!-()#$%@&[]"
assert len(AL)==81 and len(set(AL))==81
out={}
for name,start,end in [('2A','**Puzzle 2A**','**Puzzle 2B**'),('2B','**Puzzle 2B**','V sbyybjrq')]:
    seg=p.split(start)[1].split(end)[0]
    lines=[l[4:] for l in seg.split('\n') if l.startswith('    ')]
    hdr=lines[0].strip(); body=''
    for l in lines[1:]:
        assert l[0]=='|' and l[-1]=='|', repr(l)
        body+=l[1:-1]
        print(name,len(l[1:-1]))
    print(name,hdr,len(body))
    bad=[c for c in body if c not in AL]; print('chars not in alphabet',bad)
    c=collections.Counter(body); print('distinct',len(c))
    n=len(body)
    print('IC*81',sum(v*(v-1) for v in c.values())/(n*(n-1))*81)
    dd=[body[i:i+2] for i in range(0,n-1,2)]
    print('doubled digraphs even split',sum(d[0]==d[1] for d in dd), 'odd split',sum(body[i]==body[i+1] for i in range(1,n-1,2)))
    open('../results/ct_%s.txt'%name,'w').write(hdr+'\n'+body+'\n')
    out[name]=(hdr,body)
json.dump(out,open('../results/ct_level2.json','w'))
