import pickle,collections,json,re,numpy as np,sys
seq=pickle.load(open('work/seq.pkl','rb'))
SMALL={45,3,37,0,9,11,16,29,40,63,68,13}
MAZE={56,129,104,64,106,55,116,54,110,114}
rows=collections.OrderedDict()
for it in seq: rows.setdefault((it['page'],it['col'],it['row']),[]).append(it)
order=[]
for k in sorted(rows,key=lambda k:(-k[0],-k[1],-k[2])):
    order+=sorted(rows[k],key=lambda it:it['x0'])
toks=[it for it in order if it['t'] not in SMALL|MAZE]
txt=open('source/declaration_pg1.txt').read(); body=txt[txt.find('The unanimous'):]
pt=re.sub('[^A-Z]','',body.upper())
key={int(k):v for k,v in json.load(open('work/key_solver.json')).items()}
def align(A,B):
    n,m=len(A),len(B)
    D=np.zeros((n+1,m+1),np.int32);D[0,:]=np.arange(m+1);D[:,0]=np.arange(n+1)
    bt=np.zeros((n+1,m+1),np.int8)
    Bv=np.frombuffer(B.encode(),np.uint8)
    for a in range(1,n+1):
        sub=D[a-1,:-1]+(Bv!=ord(A[a-1]))
        dele=D[a-1,1:]+1
        row=np.minimum(sub,dele); b0=np.where(sub<=dele,0,1).astype(np.int8)
        # insertion along row (D[a,b-1]+1) sequential
        Da=np.empty(m+1,np.int32);Da[0]=D[a,0];bta=np.zeros(m+1,np.int8)
        for b in range(1,m+1):
            v=row[b-1];k=b0[b-1]
            if Da[b-1]+1<v: v=Da[b-1]+1;k=2
            Da[b]=v;bta[b]=k
        D[a]=Da;bt[a]=bta
    end=int(np.argmin(D[n,:]))
    a,b=n,end;ops=[]
    while a>0 or b>0:
        if a>0 and b>0 and bt[a,b]==0: ops.append(('M' if A[a-1]==B[b-1] else 'S',a-1,b-1));a-=1;b-=1
        elif a>0 and (b==0 or bt[a,b]==1): ops.append(('I',a-1,None));a-=1
        else: ops.append(('D',None,b-1));b-=1
    return D[n,end],end,ops[::-1]
for itr in range(4):
    dec=''.join(key.get(it['t'],'?') for it in toks)
    dist,end,ops=align(dec,pt[:len(dec)+300])
    c=collections.Counter(o[0] for o in ops)
    print('iter',itr,'tokens',len(toks),'dist',dist,'pt used',end,dict(c))
    votes=collections.defaultdict(collections.Counter)
    for o in ops:
        if o[0] in 'MS': votes[toks[o[1]]['t']][pt[o[2]]]+=1
    key={t:v.most_common(1)[0][0] for t,v in votes.items()}
json.dump({str(k):v for k,v in key.items()},open('work/key_align.json','w'))
pickle.dump(dict(toks=[dict(page=it['page'],col=it['col'],row=it['row'],x0=it['x0'],y0=it['y0'],x1=it['x1'],y1=it['y1'],t=it['t']) for it in toks],ops=ops,pt=pt,votes={t:dict(v) for t,v in votes.items()}),open('work/align2.pkl','wb'))
# impure types
for t,v in sorted(votes.items(),key=lambda x:-sum(x[1].values())):
    if len(v)>1: print('type',t,dict(v))
