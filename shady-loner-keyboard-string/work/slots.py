"""Map each digit to one of six 'slots' {1},{2,3},{4,5,6},{7},{8,9},{0} and look at the patterns."""
import os, collections, itertools, json
root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
s = open(os.path.join(root,'results','ciphertext.txt')).read().strip()
runs = [''.join(g) for k,g in itertools.groupby(s, key=lambda c: c.isdigit())]
D=runs[1::2]
slot={'1':'a','2':'b','3':'b','4':'c','5':'c','6':'c','7':'d','8':'e','9':'e','0':'f'}
viol=[r for r in D if len(set(slot[c] for c in r))<len(r)]
print('runs with two digits from the same slot:', viol)
pat=[''.join(slot[c] for c in r) for r in D]
print('slot strings:', ' '.join(pat))
pres=collections.Counter(''.join(sorted(set(p))) for p in pat)
print('presence patterns:', pres.most_common())
print('slot inclusion counts:', {k: sum(k in p for p in pat) for k in 'abcdef'})
# order: position (normalised) of each slot
posn=collections.defaultdict(list)
for p in pat:
    for i,c in enumerate(p): posn[c].append(i/(len(p)-1) if len(p)>1 else 0)
print('mean normalised position per slot:', {k: round(sum(v)/len(v),2) for k,v in sorted(posn.items())})
# pairwise order preference
po=collections.Counter()
for p in pat:
    for i in range(len(p)):
        for j in range(i+1,len(p)): po[p[i]+p[j]]+=1
for a,b in itertools.combinations('abcdef',2):
    print(f'{a} before {b}: {po[a+b]:2d}   {b} before {a}: {po[b+a]:2d}')
# variant choice inside multi-digit slots
print('slot b variants', collections.Counter(c for c in ''.join(D) if c in '23'))
print('slot c variants', collections.Counter(c for c in ''.join(D) if c in '456'))
print('slot e variants', collections.Counter(c for c in ''.join(D) if c in '89'))
# hand view: left = a,b,c (1-6), right = d,e,f (7,8,9,0)
hand=''.join('L' if c in 'abc' else 'R' for c in ''.join(pat))
alt=sum(1 for p in pat for x,y in zip(p,p[1:]) if (x in 'abc')!=(y in 'abc'))
tot=sum(len(p)-1 for p in pat)
print('hand alternations within runs:', alt, 'of', tot)
