import sys, itertools, collections
import os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from lines import SECTIONS
words=collections.defaultdict(list)
freq={}
for ln in open('/Users/doranchak/projects/github/kryptos/ciphers/cipher-generator/english_words__practicalcryptography_percentile_99.txt'):
    w,c=ln.split(); 
    if not w.isalpha(): continue
    freq[w]=int(c); words[len(w)].append(w)
fixed=dict(LB='A',FF='N',RX='R',HK='O',LD='E',CK='F',L7='L',KB='K',LA='S',YK='P',I='T',XT='V',J='F')
for k in sys.argv[1:]:
    if '=' in k: a,b=k.split('='); fixed[a]=b
    elif k.startswith('-'): fixed.pop(k[1:],None)
def matches(line):
    out=[]
    for w in words[len(line)]:
        m={}
        ok=True
        for g,ch in zip(line,w):
            if g in fixed:
                if fixed[g]!=ch: ok=False;break
            elif g in m:
                if m[g]!=ch: ok=False;break
            else:
                if ch in fixed.values(): ok=False;break  # unknown glyph -> unused letter
                if ch in m.values(): ok=False;break
                m[g]=ch
        if ok: out.append((freq[w],w))
    out.sort(reverse=True)
    return out
for s,ls in SECTIONS.items():
    for line in ls:
        if all(g in fixed for g in line):
            print(s,' '.join(line),'=>',''.join(fixed[g] for g in line)); continue
        ms=matches(line)
        print(s,' '.join(line),'=>',len(ms),' '.join(w for f,w in ms[:25]))
