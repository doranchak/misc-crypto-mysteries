import pickle,collections,json,re,numpy as np,sys
units=pickle.load(open('work/units.pkl','rb'))
SMALL={45,3,37,0,9,11,16,29,40,63,68,13}
MAZE={56,129,104,64,106,55,116,54,110,114}
extra_null=set(json.load(open('work/manual_fixes.json')).get('nulltypes',[]))
rowsd=collections.OrderedDict()
for u in units: rowsd.setdefault((u['page'],u['col'],u['row']),[]).append(u)
order=[]
for k in sorted(rowsd,key=lambda k:(-k[0],-k[1],-k[2])): order+=sorted(rowsd[k],key=lambda u:u['x0'])
for i,u in enumerate(order): u['ridx']=i
toks=[u for u in order if u['t'] not in SMALL|MAZE|extra_null]
txt=open('source/declaration_pg1.txt').read(); body=txt[txt.find('The unanimous'):]
pt=re.sub('[^A-Z]','',body.upper())
key={int(k):v for k,v in json.load(open('work/key_align.json')).items()}
def align(A,B):
    n,m=len(A),len(B)
    D=np.zeros((n+1,m+1),np.int32);D[0,:]=np.arange(m+1);D[:,0]=np.arange(n+1)
    bt=np.zeros((n+1,m+1),np.int8);Bv=np.frombuffer(B.encode(),np.uint8)
    for a in range(1,n+1):
        sub=D[a-1,:-1]+(Bv!=ord(A[a-1]));dele=D[a-1,1:]+1
        row=np.minimum(sub,dele);b0=np.where(sub<=dele,0,1).astype(np.int8)
        Da=np.empty(m+1,np.int32);Da[0]=D[a,0];bta=np.zeros(m+1,np.int8)
        for b in range(1,m+1):
            v=row[b-1];k=b0[b-1]
            if Da[b-1]+1<v: v=Da[b-1]+1;k=2
            Da[b]=v;bta[b]=k
        D[a]=Da;bt[a]=bta
    end=int(np.argmin(D[n,:]));a,b=n,end;ops=[]
    while a>0 or b>0:
        if a>0 and b>0 and bt[a,b]==0: ops.append(('M' if A[a-1]==B[b-1] else 'S',a-1,b-1));a-=1;b-=1
        elif a>0 and (b==0 or bt[a,b]==1): ops.append(('I',a-1,None));a-=1
        else: ops.append(('D',None,b-1));b-=1
    return D[n,end],end,ops[::-1]
for itr in range(3):
    dec=''.join(key.get(u['t'],'?') for u in toks)
    dist,end,ops=align(dec,pt[:len(dec)+300])
    votes=collections.defaultdict(collections.Counter)
    for o in ops:
        if o[0] in 'MS': votes[toks[o[1]]['t']][pt[o[2]]]+=1
    key={t:v.most_common(1)[0][0] for t,v in votes.items()}
print('tokens',len(toks),'dist',dist,'pt used',end,dict(collections.Counter(o[0] for o in ops)))
json.dump({str(k):v for k,v in key.items()},open('work/key_align.json','w'))
pickle.dump(dict(order=order,toks=toks,ops=ops,pt=pt,votes={t:dict(v) for t,v in votes.items()}),open('work/align3.pkl','wb'))
for t,v in votes.items():
    if len(v)>1: print('impure type',t,dict(v))
for n,o in enumerate(ops):
    if o[0]=='M': continue
    if o[1] is not None:
        u=toks[o[1]]; k=n
        while ops[k][2] is None and k<len(ops)-1: k+=1
        b=ops[k][2] if ops[k][2] is not None else len(pt)
        print(o[0],'type',u['t'],'key',key.get(u['t']),'p%dc%dr%d'%(u['page'],u['col'],u['row']),(u['x0'],u['y0']),'pt',pt[max(0,b-6):b]+'|'+pt[b:b+6])
    else:
        k=n
        while ops[k][1] is None: k-=1
        u=toks[ops[k][1]]
        print('D',pt[o[2]],'at pt',o[2],pt[o[2]-6:o[2]]+'['+pt[o[2]]+']'+pt[o[2]+1:o[2]+6],'after p%dc%dr%d'%(u['page'],u['col'],u['row']))
