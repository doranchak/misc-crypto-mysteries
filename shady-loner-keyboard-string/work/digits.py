import os, collections, itertools
root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
s = open(os.path.join(root,'results','ciphertext.txt')).read().strip()
runs = [(k,''.join(g)) for k,g in itertools.groupby(s, key=lambda c: 'D' if c.isdigit() else 'N')]
D = [r for k,r in runs if k=='D']
n=len(D)
print('runs containing digit d:', {d: sum(d in r for r in D) for d in '0123456789'}, 'of', n)
print('first digit', collections.Counter(r[0] for r in D).most_common())
print('last digit', collections.Counter(r[-1] for r in D).most_common())
big = collections.Counter()
for r in D:
    for a,b in zip(r,r[1:]): big[a+b]+=1
print('digit bigrams', big.most_common(25))
for r in D: print(r, ''.join(sorted(r)), 'missing', ''.join(d for d in '0123456789' if d not in r))
