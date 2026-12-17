"""Score 5-bit (A0Z25 / A1Z26 / Bacon) readings of structural bit layers with a letter-trigram LM,
against a null of random bit strings of the same length. Prints only z-scores."""
import os, itertools, math, random, collections
here=os.path.dirname(os.path.abspath(__file__)); root=os.path.dirname(here)
s=open(os.path.join(root,'results','ciphertext.txt')).read().strip()
# letter trigram LM from Norvig count_1w (top 50k)
tri=collections.Counter(); bi=collections.Counter()
for line in open(os.path.join(here,'count_1w_top50k.txt')):
    w,c=line.split('\t'); c=int(c); w='^'+w.strip().upper()+'$'
    for i in range(len(w)-2): tri[w[i:i+3]]+=c; bi[w[i:i+2]]+=c
def lp(t):
    t='^'+t; tot=0
    for i in range(len(t)-2):
        a,b=tri[t[i:i+3]]+0.5,bi[t[i:i+2]]+13.5
        tot+=math.log(a/b)
    return tot/max(1,len(t)-2)
runs=[''.join(g) for k,g in itertools.groupby(s, key=lambda c: c.isdigit())]
N=runs[0::2]; D=runs[1::2]
layers={
 'nondigit-run class (A=1)': ''.join('1' if 0x21<=ord(r[0])<=0x2f else '0' for r in N),
 'run-length parity': ''.join(str(len(r)%2) for r in runs),
 'digit-run length parity': ''.join(str(len(r)%2) for r in D),
 'nondigit length-1 in base 4': ''.join(format(len(r)-1,'02b') for r in N),
 'letter case (upper=1)': ''.join('1' if c.isupper() else '0' for c in s if c.isalpha()),
 'digit-run contains 0': ''.join('1' if '0' in r else '0' for r in D),
 'digit parity': ''.join(str(int(c)%2) for c in s if c.isdigit()),
 'char is digit': ''.join('1' if c.isdigit() else '0' for c in s),
 'digit-run uses 2 (vs 3)': ''.join('1' if '2' in r else '0' for r in D if ('2' in r) != ('3' in r)),
 'digit-run contains 7': ''.join('1' if '7' in r else '0' for r in D),
 'digit-run contains 8 or 9': ''.join('1' if ('8' in r or '9' in r) else '0' for r in D),
 'digit-run contains 4, 5 or 6': ''.join('1' if any(x in r for x in '456') else '0' for r in D),
 '1 at start of digit run': ''.join('1' if r[0]=='1' else '0' for r in D),
}
def readings(bb):
    for inv in (0,1):
        b=''.join(str(int(x)^inv) for x in bb)
        for off in range(5):
            ch=[int(b[i:i+5],2) for i in range(off,len(b)-4,5)]
            if len(ch)<6: continue
            yield ''.join(chr(65+v) if v<26 else 'Z' for v in ch)
            yield ''.join(chr(64+v) if 1<=v<=26 else 'Z' for v in ch)
            bacon24='ABCDEFGHIKLMNOPQRSTUWXYZ'
            yield ''.join(bacon24[v] if v<24 else 'Z' for v in ch)
random.seed(2)
print(f'{"layer":32s} bits  best-LM  null-mean  null-sd   z')
for name,bb in layers.items():
    best=max(lp(t) for t in readings(bb))
    nulls=[max(lp(t) for t in readings(''.join(random.choice('01') for _ in bb))) for _ in range(300)]
    m=sum(nulls)/len(nulls); sd=(sum((x-m)**2 for x in nulls)/len(nulls))**.5
    print(f'{name:32s} {len(bb):4d}  {best:7.3f}  {m:8.3f}  {sd:7.3f}  {(best-m)/sd:+.2f}')
