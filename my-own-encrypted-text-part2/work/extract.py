import json,re,collections,sys
post=json.load(open('../dl/post.json'))['data'][0]
s=post['selftext']
m='Try to decipher it!:'
txt=s[s.index(m)+len(m):]
print(repr(txt[:5]))
txt=txt[2:]
esc=collections.Counter(re.findall(r'\\(.)',txt,flags=re.S)); print('escapes',esc)
txt=re.sub(r'\\(.)',r'\1',txt,flags=re.S)
raw=bytearray()
for ch in txt:
    o=ord(ch)
    raw+= bytes([o]) if o<0xA0 else ch.encode('cp1250')
open('raw.bin','wb').write(raw)
print(len(raw))
c=collections.Counter(raw)
print(sorted(c.items(),key=lambda x:-x[1])[:40])
print('distinct',len(c))
print('nl positions',[i for i,x in enumerate(raw) if x in (10,13)])
print('space positions',[i for i,x in enumerate(raw) if x==32])
