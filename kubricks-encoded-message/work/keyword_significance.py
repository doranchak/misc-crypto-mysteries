"""How surprising is the single dictionary hit GENETICS?
argv: en_full.txt (hermitdave/FrequencyWords 2018 en: 'word count', most frequent first), words_alpha.txt (dwyl/english-words), google20k.txt"""
import sys
from collections import Counter
KEY=(4,2,6,3,8,5,1,7)    # rank of each plaintext column = order in which it is taken off
TAKE=(7,2,4,1,6,3,8,5)   # inverse permutation (the other way a keyword could be applied)
def ranks(w,rtl=False):
    o=sorted(range(len(w)),key=lambda i:(w[i],-i if rtl else i)); r=[0]*len(w)
    for k,i in enumerate(o): r[i]=k+1
    return tuple(r)
dic={w.strip().upper() for w in open('/usr/share/dict/words')}|{w.strip().upper() for w in open(sys.argv[2])}
F=[l.split()[0].upper() for l in open(sys.argv[1],encoding='utf8',errors='replace') if len(l.split())==2]
F8=[w for w in F if len(w)==8 and w.isascii() and w.isalpha()]
D8=[w for w in F8 if w in dic]
print('8-letter tokens:',len(F8),'of which dictionary words:',len(D8),'| all 8-letter dictionary words:',sum(len(w)==8 for w in dic))
g=D8.index('GENETICS')+1
print('GENETICS is dictionary word no.',g,'by frequency; token no.',F8.index('GENETICS')+1)
for name,rtl,k in (('KEY, repeated letters numbered left to right',0,KEY),('KEY, repeated letters right to left',1,KEY),('inverse order as key',0,TAKE),('KEY read backwards',0,KEY[::-1])):
    h=[(i+1,w) for i,w in enumerate(D8) if ranks(w,rtl)==k]; t=[(i+1,w) for i,w in enumerate(F8) if ranks(w,rtl)==k and w not in dic]
    print(name,'| dictionary:',h[:10],'| other tokens (names etc.):',len(t),t[:12])
allhits=sorted(w for w in dic if len(w)==8 and ranks(w)==KEY); print('any dictionary word, however rare:',allhits)
for n in (g,5000,10000,len(D8)):
    c=Counter(ranks(w) for w in D8[:n]); print(f'commonest {n} words: {len(c)} distinct column orders of 40320 ({100*len(c)/40320:.1f}%), so chance of >=1 hit on a random order is about that')
G=[w.strip().upper() for w in open(sys.argv[3])][:5000]
G=[w for w in G if (len(w)>2 and w in dic) or w in ('A','I','AN','AT','BY','GO','HE','IN','IS','IT','ME','MY','NO','OF','ON','OR','SO','TO','UP','US','WE')]
by={}
for w in G: by.setdefault(len(w),[]).append(w)
h=[]; n=0
for a in range(1,8):
    for x in by.get(a,[]):
        for y in by.get(8-a,[]):
            n+=1
            if ranks(x+y)==KEY: h.append(x+' '+y)
print('two-word combinations of 5000 common words:',n,'tried,',len(h),'hits (so a two-word key cannot be pinned down)')
