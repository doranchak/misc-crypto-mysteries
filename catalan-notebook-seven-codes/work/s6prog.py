import pickle,math
S=pickle.load(open('ca_stats.pkl','rb'));wc=S['wc']
A='ABCDEFGHIJKLMNOPQRSTUVWXYZ'
en={}
for w in open('/usr/share/dict/words'):
    w=w.strip().upper()
    if w.isalpha(): en[w]=1
groups=["N","D","N","CC","I","R","FL","XHFID"]
full="CN CD CN CC CC CI CR CFCL CXCHCFCICD".split()
res=[]
for a in range(26):
  for b in range(-13,14):
    for mode in ('second','full'):
      out=[];j=0
      src=groups if mode=='second' else full
      for g in src:
        w=''
        for c in g:
            j+=1
            w+=A[(A.index(c)-a-b*j)%26]
        out.append(w)
      if mode=='full':
        # take second letters
        out2=[''.join(w[1::2]) for w in out]
      else: out2=out
      s=sum(1 for w in out2 if (len(w)>1 and w in en) or w in ('A','I'))
      c=sum(1 for w in out2 if w in wc and wc[w]>100)
      res.append((max(s,c),s,c,a,b,mode,' '.join(out2)))
res.sort(reverse=True)
for r in res[:10]: print(r)
