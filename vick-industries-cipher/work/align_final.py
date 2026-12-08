import pickle,collections,json,re,numpy as np
order=pickle.load(open('work/final_units.pkl','rb'))
toks=[u for u in order if not u['null']]
txt=open('source/declaration_pg1.txt').read(); body=txt[txt.find('The unanimous'):]
pt=re.sub('[^A-Z]','',body.upper())
pt=pt.replace('HATHSHOWN','HATHSHEWN')   # cipher follows the engrossed spelling "shewn"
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
print('letters',len(toks),'edit dist',dist,'pt letters',end,dict(collections.Counter(o[0] for o in ops)))
for o in ops:
    if o[1] is not None: toks[o[1]]['pt']=pt[o[2]] if o[2] is not None else None; toks[o[1]]['op']=o[0]
json.dump({str(k):v for k,v in key.items()},open('work/key_final.json','w'))
pickle.dump(dict(order=order,ops=ops,pt=pt,end=end,votes={t:dict(v) for t,v in votes.items()}),open('work/final_align.pkl','wb'))
for t,v in votes.items():
    if len(v)>1: print('impure type',t,dict(v))
for n,o in enumerate(ops):
    if o[0]=='M': continue
    k=n
    while ops[k][2] is None and k<len(ops)-1: k+=1
    b=ops[k][2] if ops[k][2] is not None else end
    if o[1] is not None:
        u=toks[o[1]]
        print(o[0],'type',u['t'],'key',key.get(u['t']),'p%dc%d'%(u['page'],u['col']),(u['x0'],u['y0']),'pt',pt[max(0,b-8):b]+'|'+pt[b:b+8])
    else:
        print('D',pt[o[2]],'pt idx',o[2],pt[o[2]-8:o[2]]+'['+pt[o[2]]+']'+pt[o[2]+1:o[2]+8])
