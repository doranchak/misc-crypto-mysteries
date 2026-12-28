import sys,re,random; sys.path.insert(0,'.')
from wordshift_viterbi import *
txt=open(CORP+'/pg1342.txt',errors='ignore').read()
words=re.findall(r'[A-Za-z]+',txt[200000:])
random.seed(int(sys.argv[1]) if len(sys.argv)>1 else 0)
o=random.randrange(10000); W=[]; L=0
while L<406: W.append(words[o].upper()); L+=len(words[o]); o+=1
key=sys.argv[2] if len(sys.argv)>2 else 'LIGHT'
C='';P=''
for j,w in enumerate(W):
    s=ord(key[j%len(key)])-65
    C+=''.join(chr((ord(x)-65+s)%26+65) for x in w); P+=w
C=C[:406];P=P[:406]
for pen in (1.0,2.0,3.0,4.0):
    sc,sh,dec=viterbi(C,pen=pen)
    acc=sum(a==b for a,b in zip(dec,P))/len(P)
    print(pen,round(sc,1),'acc',round(acc,3),dec[:60])
