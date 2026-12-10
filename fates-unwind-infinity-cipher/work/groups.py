import json,collections,itertools
d=json.load(open('work/cipher.json')); b=d['body']
def ioc(s):
    c=collections.Counter(s); n=len(s); return 26*sum(v*(v-1) for v in c.values())/(n*(n-1))
for P in (8,16,24,32,40,48):
    cols=[b[i::P] for i in range(P)]
    print(P,[round(ioc(c),2) for c in cols])
cols=[b[i::8] for i in range(8)]
print('merged 1-6',round(ioc(''.join(cols[1:7])),3))
print('merged 1-6 + 0',round(ioc(''.join(cols[0:7])),3))
print('merged 1-6 + 7',round(ioc(''.join(cols[1:8])),3))
print('merged 0+7',round(ioc(cols[0]+cols[7]),3))
# column 0 split by period 16
for off in range(0,16,8):
    print('col',off,'of 16',round(ioc(b[off::16]),3))
