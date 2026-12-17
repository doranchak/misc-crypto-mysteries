import json,sys
from collections import Counter
d=json.load(open(sys.argv[1]))['data'][0]['selftext']
lines=[l for l in d.split('\n') if l.strip()]
parts=[l.split('. ',2)[-1].strip() for l in lines[2:]]
def ic(s):
    c=Counter(s);n=len(s)
    return sum(v*(v-1) for v in c.values())/(n*(n-1))
for p in parts:
    s=''.join(x[0] for x in p.split())
    print(len(s),s,'IC=%.4f'%ic(s))
    print('  ',sorted(Counter(s).items(),key=lambda x:-x[1]))
allc=''.join(''.join(x[0] for x in p.split()) for p in parts)
print('all',len(allc),'IC=%.4f'%ic(allc))
# caesar
for p in parts:
    s=''.join(x[0] for x in p.split())
    for k in range(26):
        print(k,''.join(chr((ord(c)-97-k)%26+97) for c in s))
    print()
