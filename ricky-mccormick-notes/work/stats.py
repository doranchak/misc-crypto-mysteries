import re, collections, json, math, sys
sys.path.insert(0, '.')
from transcription import all_text, letters
T = all_text()
L = letters(T)
n = len(L)
c = collections.Counter(L)
ioc = sum(v*(v-1) for v in c.values())/(n*(n-1))
print("letters", n, "distinct", len(c), "IoC %.4f" % ioc, "x26 = %.2f" % (ioc*26))
print("freq:", " ".join(f"{k}{v}" for k,v in c.most_common()))
vow = sum(c[x] for x in "AIOU"); print("A+I+O+U share %.3f  E share %.3f" % (vow/n, c['E']/n))
# E context
toks = re.findall(r"[A-Z']+|\d+(?:[./]\d+)*|[()\-]", T.replace("\n"," \n "))
# E followed by what
after = collections.Counter(); before = collections.Counter()
for line in T.split("\n"):
    for i,ch in enumerate(line):
        if ch=='E':
            nxt = line[i+1] if i+1<len(line) else '$'
            prv = line[i-1] if i>0 else '^'
            after['letter' if nxt.isalpha() else 'sep'] += 1
            before[prv] += 1
print("E followed by:", dict(after)); print("E preceded by:", before.most_common(12))
# repeated ngrams on spaceless text
for k in range(3,9):
    g = collections.Counter(L[i:i+k] for i in range(n-k+1))
    rep = [(s,v) for s,v in g.most_common() if v>=3]
    print(k, rep[:25])
# words split on space/hyphen/paren
words = [w for w in re.split(r"[\s()\-]+", T) if w]
print("chunks", len(words))
ends = collections.Counter(re.sub(r"[^A-Z]","",w)[-2:] for w in words if re.search('[A-Z]',w))
print("chunk endings:", ends.most_common(10))
# split on E
segs = [s for s in re.split(r"E|[^A-Z]+", L) if s]
segs = [s for s in re.split(r"E", re.sub(r"[^A-Z]","",T.replace("\n","")))]
sc = collections.Counter(segs)
print("E-split segments: n=%d types=%d" % (len(segs), len(sc)))
print(sc.most_common(30))
# split on SE and NCBE
