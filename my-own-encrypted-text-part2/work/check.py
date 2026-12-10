w=open('../sources/arany_lacinak.wiki',encoding='utf-8').read()
body=w[w.index('<poem>')+6:w.index('</poem')].strip('\n')
part=body[body.index('Volt egy ember'):].rstrip()
part=part.replace("'", '’').replace('Elment','elment').replace('Merítette','Meritette').replace('Ott az ürge.','Ott az ürge,')
pb=part.replace('\n','\r\n').encode('utf-8')
ct=open('ct.bin','rb').read()
print(len(pb),len(ct))
def rotl(v,s): return ((v<<s)|(v>>(8-s)))&255
RUNS={0}|{rotl((1<<L)-1,s) for L in range(1,9) for s in range(8)}
for i in range(len(pb)):
    x=pb[i]^ct[i]
    if x not in RUNS:
        print(i,'%02x %02x %02x'%(ct[i],pb[i],x), pb[i-10:i+5])
raw=open('raw.bin','rb').read()
print([i for i in range(len(raw)-1) if raw[i:i+2]==b'\n\n'])
import collections
ks=[a^b for a,b in zip(pb,ct)]
print(collections.Counter('%02x'%k for k in ks).most_common())
sp=[i for i,c in enumerate(ct) if c==0x20]
print('space ct positions', [(i,'%02x'%pb[i],'%02x'%ks[i],'%02x'%(pb[i]^0)) for i in sp])
lf=[i for i,c in enumerate(ct) if c==0x0a]
print('LF ct positions', [(i,'%02x'%pb[i],'%02x'%ks[i]) for i in lf])
