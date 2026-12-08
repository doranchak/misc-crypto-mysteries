import pickle,collections,re
A=pickle.load(open('work/align.pkl','rb'))
toks=A['toks'];ops=A['ops']
txt=open('source/declaration_pg1.txt').read(); i0=txt.find('The unanimous'); body=txt[i0:]
li=[k for k,ch in enumerate(body) if ch.isalpha()]  # pt index -> body index
MAZE={56,129,104,64,106,55,116,54,110,114}
# map token idx -> pt idx of next matched
nextb={}
pend=[]
for o in ops:
    if o[0] in 'MS':
        for a in pend: nextb[a]=o[2]
        pend=[]; 
    elif o[0]=='I': pend.append(o[1])
run=[];prev=None
for a in sorted(nextb):
    t=toks[a][5]
    if t in MAZE:
        b=nextb[a]; k=li[b]
        ctx=body[max(0,k-25):k].replace('\n',' ')+' ▮ '+body[k:k+15].replace('\n',' ')
        print(a,t,toks[a][:3],'|',ctx)
