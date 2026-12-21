import collections
L = open('results/ciphertext_AZ.txt').read()
paras = [p for p in L.split('\n') if p.strip()]
def freq(col):
    c=collections.Counter(col); n=len(col); return [c.get(chr(65+i),0)/n for i in range(26)]
def mic(f,g,s):  # shift g by s
    return sum(f[i]*g[(i+s)%26] for i in range(26))*26
for k,p in [(2,11),(3,13),(4,16)]:
    s=[c for c in paras[k] if c.isalpha()]
    F=[freq(s[i::p]) for i in range(p)]
    # pairwise best shifts and values
    print('para',k,'p',p)
    rel=[0]
    for j in range(1,p):
        vals=sorted(((mic(F[0],F[j],t),t) for t in range(26)),reverse=True)
        print(' col',j,'best',[(round(v,2),t) for v,t in vals[:3]])
