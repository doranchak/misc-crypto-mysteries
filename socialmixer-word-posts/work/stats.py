import sys, collections
txt=open(sys.argv[1]).read()
hdr,body=txt.split(':',3)[:3],txt.split(':',3)[3]
words=body.split()
print('header',hdr,'nwords',len(words))
first=collections.Counter(w[0].lower() for w in words)
print('first letters',sorted(first.items()))
def case(w):
    if w.isupper() and len(w)>1: return 'U'
    if w[0].isupper(): return 'C'
    return 'l'
cc=collections.Counter(case(w) for w in words); print('case',cc)
lc=collections.Counter(len(w) for w in words); print('len',sorted(lc.items()))
print('len x case',sorted(collections.Counter((len(w),case(w)) for w in words).items()))
dup=collections.Counter(w.lower() for w in words); print('repeats',[(w,c) for w,c in dup.items() if c>1])
print('distinct lower',len(dup))
# second letters
print('second',sorted(collections.Counter(w[1].lower() for w in words).items()))
print('last',sorted(collections.Counter(w[-1].lower() for w in words).items()))
digits=''.join(str(ord(w[0].lower())-97) for w in words)
print('digits',digits)
cases=''.join(case(w) for w in words); print('cases',cases)
print('lens',''.join(str(len(w)) for w in words))
