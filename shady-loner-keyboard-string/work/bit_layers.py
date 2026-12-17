"""Try binary/base-4 readings of structural features (class, lengths, letter case) as hidden text.
Prints only scores (fraction of output chars that are letters/space) and the best layer/offset; no raw text."""
import os, itertools, json, random
root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
s = open(os.path.join(root,'results','ciphertext.txt')).read().strip()
runs=[''.join(g) for k,g in itertools.groupby(s, key=lambda c: c.isdigit())]
N=runs[0::2]; D=runs[1::2]
A=lambda r: 0x21<=ord(r[0])<=0x2f
layers={
 'nondigit-run class A=1': ''.join('1' if A(r) else '0' for r in N),
 'run length parity (all runs)': ''.join(str(len(r)%2) for r in runs),
 'digit-run length parity': ''.join(str(len(r)%2) for r in D),
 'nondigit-run length parity': ''.join(str(len(r)%2) for r in N),
 'nondigit length-1 base4 -> bits': ''.join(format(len(r)-1,'02b') for r in N),
 'letter case upper=1': ''.join('1' if c.isupper() else '0' for c in s if c.isalpha()),
 'digit-run contains 0': ''.join('1' if '0' in r else '0' for r in D),
 'digit-run has 2 (vs 3)': ''.join('1' if '2' in r else '0' for r in D if ('2' in r) or ('3' in r)),
 'char is digit': ''.join('1' if c.isdigit() else '0' for c in s),
 'digit parity': ''.join(str(int(c)%2) for c in s if c.isdigit()),
}
def score_text(t):
    return sum(ch.isalpha() or ch==' ' for ch in t)/max(1,len(t))
res=[]
for name,b in layers.items():
    for inv in (0,1):
        bb=''.join('1' if (x=='1')^inv else '0' for x in b)
        for w in (5,7,8):
            for off in range(w):
                chunks=[bb[i:i+w] for i in range(off,len(bb)-w+1,w)]
                if len(chunks)<5: continue
                if w==5:
                    t=''.join(chr(64+int(c,2)) if 1<=int(c,2)<=26 else '#' for c in chunks)  # A1Z26
                    t2=''.join(chr(65+int(c,2)) if int(c,2)<26 else '#' for c in chunks)      # A0Z25 (Bacon 26)
                    sc=max(score_text(t),score_text(t2))
                    # English-likeness: crude vowel share among letters
                else:
                    t=''.join(chr(int(c,2)) for c in chunks); sc=score_text(t)
                res.append((round(sc,2),name,'inv' if inv else '',w,off,len(chunks)))
res.sort(reverse=True)
for r in res[:12]: print(r)
# null control: same procedure on random bit strings of the same lengths
random.seed(11); best=[]
for _ in range(200):
    m=0
    for name,b in layers.items():
        bb=''.join(random.choice('01') for _ in b)
        for w in (7,8):
            for off in range(w):
                chunks=[bb[i:i+w] for i in range(off,len(bb)-w+1,w)]
                if len(chunks)<5: continue
                m=max(m,score_text(''.join(chr(int(c,2)) for c in chunks)))
    best.append(m)
print('null (random bits) best 7/8-bit letter share: mean %.2f max %.2f'%(sum(best)/len(best),max(best)))
