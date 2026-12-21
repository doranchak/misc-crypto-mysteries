import re, collections
cp437 = '☺☻♥♦♣♠•◘○◙♂♀♪♫☼►◄↕‼¶§▬↨↑↓→←∟↔▲▼'
code = {ch: i+1 for i, ch in enumerate(cp437)}
txt = open('results/ciphertext.txt').read()
L = ''.join(chr(64+code[c]) if c in code else c for c in txt)
open('results/ciphertext_AZ.txt','w').write(L)
letters = [c for c in L if c.isalpha()]
def ic(s):
    n=len(s); c=collections.Counter(s); return sum(v*(v-1) for v in c.values())/(n*(n-1)) if n>1 else 0
print('N letters', len(letters), 'IC', round(ic(letters)*26,3))
words = re.findall(r'[A-Z]+', L)
print('words', len(words))
# IC by position in word
for p in range(8):
    col = [w[p] for w in words if len(w)>p]
    print('pos',p,len(col), round(ic(col)*26,3), collections.Counter(col).most_common(5))
# IC by position from word end
for p in range(1,5):
    col = [w[-p] for w in words if len(w)>=p]
    print('end',p,len(col), round(ic(col)*26,3), collections.Counter(col).most_common(5))
wc = collections.Counter(words)
print([ (w,n) for w,n in wc.most_common(40) if n>1])
print(collections.Counter(len(w) for w in words).most_common())
