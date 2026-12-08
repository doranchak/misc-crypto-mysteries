import pickle,collections
A=pickle.load(open('work/align2.pkl','rb'))
toks=A['toks'];ops=A['ops'];pt=A['pt']
import json
key={int(k):v for k,v in json.load(open('work/key_align.json')).items()}
last=None
for n,o in enumerate(ops):
    if o[0]!='M':
        if o[0]=='D':
            # find neighbouring token
            k=n
            while ops[k][1] is None and k>0: k-=1
            t=toks[ops[k][1]]
            print('D missing pt',o[2],pt[max(0,o[2]-6):o[2]]+'['+pt[o[2]]+']'+pt[o[2]+1:o[2]+6],'after tok p%dc%dr%d'%(t['page'],t['col'],t['row']))
        else:
            t=toks[o[1]]
            ctx=pt[max(0,(o[2] or 0)-6):(o[2] or 0)+6] if o[2] is not None else ''
            # nearest pt pos
            k=n
            while ops[k][2] is None and k<len(ops)-1: k+=1
            b=ops[k][2]
            print(o[0],'tok',o[1],'type',t['t'],'key',key.get(t['t']),'p%dc%dr%d y%d'%(t['page'],t['col'],t['row'],t['y0']),'pt',pt[max(0,b-6):b]+'|'+pt[b:b+6])
print('end of plaintext used:',pt[1700:1710])
