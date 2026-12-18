import sys, collections, re
words=open(sys.argv[1]).read().split(':',3)[3].split()
dw=[w.strip() for w in open('/usr/share/dict/words')]
s34=[w for w in dw if 3<=len(w)<=4 and w.isalpha()]
fl=collections.Counter(w[0].lower() for w in s34)
obs=collections.Counter(w[0].lower() for w in words)
tot=sum(fl[c] for c in 'abcdefghij')
print('letter obs  web2-3/4-letter-share*406')
for c in 'abcdefghij': print(c, obs[c], round(fl[c]/tot*406,1))
lowset=set(w.lower() for w in dw)
exact=set(dw)
inw=[w for w in words if w.lower() in lowset]
print('in web2 (case-insens):',len(inw),'/',len(words))
print('not in web2:',sorted(set(w for w in words if w.lower() not in lowset)))
ex=collections.Counter(words); print('exact-case repeat pairs',sum(c*(c-1)//2 for c in ex.values()), [w for w,c in ex.items() if c>1])
lo=collections.Counter(w.lower() for w in words); print('case-insens repeat pairs',sum(c*(c-1)//2 for c in lo.values()))
