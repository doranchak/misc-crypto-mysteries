import pickle,collections,json,re
seq=pickle.load(open('work/seq.pkl','rb'))
SMALL={45,3,37,0,9,11,16,29,40,63,68,13}
key={int(k):v for k,v in json.load(open('work/key_solver.json')).items()}
# reading order
rows=collections.OrderedDict()
for it in seq: rows.setdefault((it['page'],it['col'],it['row']),[]).append(it)
order=[]
for k in sorted(rows,key=lambda k:(-k[0],-k[1],-k[2])):
    order+=sorted(rows[k],key=lambda it:it['x0'])
toks=[it for it in order if it['t'] not in SMALL]
dec=''.join(key.get(it['t'],'?') for it in toks)
txt=open('source/declaration_pg1.txt').read()
i=txt.find('The unanimous'); body=txt[i:]
pt=re.sub('[^A-Z]','',body.upper())
print(len(toks),len(dec))
# global alignment (edit distance) between dec and pt prefix
import numpy as np
A=dec;B=pt[:len(dec)+200]
n,m=len(A),len(B)
D=np.zeros((n+1,m+1),int);D[0,:]=0;D[:,0]=np.arange(n+1)  # free start? no: start at 0
D[0,:]=np.arange(m+1)
bt=np.zeros((n+1,m+1),np.int8)
for a in range(1,n+1):
    for b in range(1,m+1):
        c=[D[a-1,b-1]+(A[a-1]!=B[b-1]),D[a-1,b]+1,D[a,b-1]+1]
        k=int(np.argmin(c));D[a,b]=c[k];bt[a,b]=k
end=int(np.argmin(D[n,:]))
print('edit distance',D[n,end],'pt length used',end)
# backtrack
a,b=n,end;ops=[]
while a>0 or b>0:
    if a>0 and b>0 and bt[a,b]==0: ops.append(('M' if A[a-1]==B[b-1] else 'S',a-1,b-1));a-=1;b-=1
    elif a>0 and (b==0 or bt[a,b]==1): ops.append(('I',a-1,None));a-=1
    else: ops.append(('D',None,b-1));b-=1
ops.reverse()
c=collections.Counter(o[0] for o in ops);print(c)
pickle.dump(dict(toks=[(it['page'],it['col'],it['row'],it['x0'],it['y0'],it['t']) for it in toks],ops=ops,pt=pt,dec=dec),open('work/align.pkl','wb'))
# print insertions/deletions with context
for o in ops:
    if o[0] in 'ID':
        ti=o[1] if o[0]=='I' else None
        print(o, (toks[o[1]]['page'],toks[o[1]]['col'],toks[o[1]]['t']) if ti is not None else '')
