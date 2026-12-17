import os, collections, itertools
root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
s = open(os.path.join(root,'results','ciphertext.txt')).read().strip()
def cls(c):
    if c.isdigit(): return 'D'
    if c.isupper(): return 'U'
    if c.islower(): return 'L'
    return 'P'
def cls2(c):
    if c.isdigit(): return 'D'
    if c.isalpha(): return 'A'
    return 'P'
runs = [(k,''.join(g)) for k,g in itertools.groupby(s, key=lambda c: 'D' if c.isdigit() else 'N')]
print('runs', len(runs))
print(' '.join(r for _,r in runs))
D = [r for k,r in runs if k=='D']; N=[r for k,r in runs if k=='N']
print('digit runs', len(D), 'lengths', collections.Counter(map(len,D)))
print('non-digit runs', len(N), 'lengths', collections.Counter(map(len,N)))
print('digit runs with repeated digit:', [r for r in D if len(set(r))<len(r)])
print('nondigit runs with repeated char:', [r for r in N if len(set(r))<len(r)])
print('class counts', collections.Counter(cls(c) for c in s))
print('digit freq', sorted(collections.Counter(c for c in s if c.isdigit()).items()))
print('punct freq', sorted(collections.Counter(c for c in s if cls(c)=='P').items(), key=lambda x:-x[1]))
print('letter freq', sorted(collections.Counter(c for c in s if c.isalpha()).items(), key=lambda x:-x[1]))
# punctuation sub-runs by ascii block
def blk(c):
    o=ord(c)
    if 0x21<=o<=0x2f: return 'p1'
    if 0x3a<=o<=0x40: return 'p2'
    if 0x5b<=o<=0x60: return 'p3'
    if 0x7b<=o<=0x7e: return 'p4'
    return cls(c)
print([ (k,''.join(g)) for k,g in itertools.groupby(s,key=blk) if k.startswith('p')])
# adjacent identical chars
print('doubles', [(i,s[i:i+2]) for i in range(len(s)-1) if s[i]==s[i+1]])
