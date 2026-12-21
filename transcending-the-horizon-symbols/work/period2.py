import collections
L = open('results/ciphertext_AZ.txt').read()
paras = [p for p in L.split('\n') if p.strip()]
def ic(x):
    n=len(x); c=collections.Counter(x); return sum(v*(v-1) for v in c.values())/(n*(n-1)) if n>1 else 0
off=0
for k,p in enumerate(paras):
    s=[c for c in p if c.isalpha()]
    best = sorted(((sum(ic(s[i::q]) for i in range(q))/q*26, q) for q in range(1,30)), reverse=True)[:4]
    print(k, 'start', off, 'len', len(s), 'ic1', round(ic(s)*26,3), [(round(a,2),q) for a,q in best])
    off+=len(s)
s=[c for c in L if c.isalpha()]
for st in range(0, len(s), 400):
    seg = s[st:st+400]
    print(st, round(sum(ic(seg[i::13]) for i in range(13))/13*26,3), round(sum(ic(seg[i::26]) for i in range(26))/26*26,3))
