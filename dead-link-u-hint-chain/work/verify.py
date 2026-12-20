# Re-encode the plaintext and check it reproduces the posted Morse exactly; also count parses.
import json, sys
from functools import lru_cache
post=json.load(open(sys.argv[1]))['data'][0]['selftext'].split('\n')[0]
PT='Stay tuned RuleNumberZero@protonmail.com'
K=8
def caesar(s,k):
    out=''
    for ch in s:
        o=ord(ch)
        if 65<=o<=90: out+=chr((o-65+k)%26+65)
        elif 97<=o<=122: out+=chr((o-97+k)%26+97)
        else: out+=ch
    return out
CT=caesar(PT,K)
bits=''.join(format(ord(c),'b') for c in CT)
morse=' '.join({'1':'.----','0':'-----'}[x] for x in bits)
print('caesar+8 text :',CT)
print('bits          :',len(bits))
print('Morse matches post exactly:',morse==post)
print('token lengths :',[len(format(ord(c),'b')) for c in CT])
# ambiguity: number of parses into printable ASCII (no leading zeros)
b=''.join('1' if t=='.----' else '0' for t in post.split())
n=len(b)
@lru_cache(None)
def cnt(i,allowed):
    if i==n: return 1
    if b[i]!='1': return 0
    c=0
    for L in range(1,8):
        if i+L<=n and int(b[i:i+L],2) in allowed: c+=cnt(i+L,allowed)
    return c
P=frozenset(range(32,127))
LS=frozenset(list(range(65,91))+list(range(97,123))+[32,46,64])
print('parses into printable ASCII:',cnt(0,P))
print('parses into letters/space/./@:',cnt(0,LS))
