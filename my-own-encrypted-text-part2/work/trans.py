import collections
exec(open('check.py').read().split('import collections')[0].replace("print(","(lambda *a,**k:None)("))
ks=[a^b for a,b in zip(pb,ct)]
order=[0xe3,0xe7,0x87,0xff,0xdf,0x20,0xf9,0x1c,0x06,0x01,0x0e,0xfe,0x18,0xf1,0x78,0x00]
tr=collections.Counter(zip(ks,ks[1:])); c=collections.Counter(ks[:-1]); c2=collections.Counter(ks[1:])
n=len(ks)-1
print('      '+' '.join('%4s'%('%02x'%b) for b in order))
for a in order:
    row=[]
    for b in order:
        o=tr[(a,b)]; e=c[a]*c2[b]/n
        row.append('%4s'%(str(o)+('+' if o>e*2 and o>=4 else ('-' if o<e/3 and e>=4 else ''))))
    print('%02x %3d '%(a,c[a])+' '.join(row))
