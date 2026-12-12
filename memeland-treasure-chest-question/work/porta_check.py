C='tak yzbm hdqoeifs ovsgf zds gsqm wm ysnqxzbp'
P='how many treasure chest are seen in memeland'
pairs='AB CD EF GH IJ KL MN OP QR ST UV WX YZ'.split()
for sign,name in [(1,'Wikipedia/dCode variant (CD: A->O)'),(-1,'reverse variant (CD: A->Z)')]:
    out=[]
    for cw,pw in zip(C.split(),P.split()):
        w=[]
        for c,p in zip(cw,pw):
            c=ord(c)-97;p=ord(p)-97
            # check halves
            if (p<13)==(c<13): w.append('!');continue
            lo,hi=(p,c) if p<13 else (c,p)
            k=(sign*(hi-13-lo))%13
            w.append(pairs[k])
        out.append(' '.join(w))
    print(name)
    for o in out: print('   ',o)
