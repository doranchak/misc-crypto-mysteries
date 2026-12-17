import sys, re, collections
src = open(sys.argv[1], encoding='utf-8').read()
lines = [l for l in src.split('\n') if not l.startswith('#') and '■' not in l]
text = '\n'.join(lines)
latin = [c for c in text.lower() if 'a' <= c <= 'z']
allL = [c for c in text.lower() if c.isalpha()]
print('latin letters', len(latin), 'all letters', len(allL))
def ic(s):
    n=len(s); f=collections.Counter(s)
    return sum(v*(v-1) for v in f.values())/(n*(n-1))
print('IC latin', round(ic(latin)*26,3))
print(collections.Counter(latin).most_common())
print(collections.Counter(c for c in allL if not 'a'<=c<='z'))
for mode,seq in [('latin-only',latin),('all-letters',allL)]:
    print(mode)
    for p in range(1,31):
        cols=[seq[i::p] for i in range(p)]
        print(p, round(sum(ic(c) for c in cols)/p*26,3))
