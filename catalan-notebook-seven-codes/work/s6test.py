A='ABCDEFGHIJKLMNOPQRSTUVWXYZ'
import pickle
S=pickle.load(open('ca_stats.pkl','rb'));wc=S['wc']
en=set(w.strip().upper() for w in open('/usr/share/dict/words') if w.strip().isalpha() and len(w.strip())>1)|{'A','I'}
s="N D N CC I R FL XHFID"
s2="N D NCCIR FL XHFID"
for name,t in (('fine',s),('coarse',s2)):
  for a in (1,3,5,7,9,11,15,17,19,21,23,25):
    for b in range(26):
        out=''.join(A[(a*A.index(c)+b)%26] if c!=' ' else ' ' for c in t)
        ws=out.split()
        ca=sum(1 for w in ws if w in wc and wc[w]>50)
        e=sum(1 for w in ws if w in en)
        if ca>=len(ws)-1 or e>=len(ws)-1: print(name,a,b,out,ca,e)
