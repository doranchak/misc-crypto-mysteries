import pickle,json,collections
seq=pickle.load(open('work/seq.pkl','rb'))
A=pickle.load(open('work/align2.pkl','rb'))
key={int(k):v for k,v in json.load(open('work/key_align.json')).items()}
SMALL={45,3,37,0,9,11,16,29,40,63,68,13}
MAZE={56,129,104,64,106,55,116,54,110,114}
toks=A['toks'];ops=A['ops']
cnt=collections.Counter(it['t'] for it in seq)
ins=[toks[o[1]] for o in ops if o[0]=='I']
def gap(a,b):
    gx=max(0,max(a['x0'],b['x0'])-min(a['x1'],b['x1'])); gy=max(0,max(a['y0'],b['y0'])-min(a['y1'],b['y1']))
    return max(gx,gy)
merges=[]
for t in ins:
    if t['t'] in key and cnt[t['t']]>3: continue
    best=None
    for it in seq:
        if it['page']!=t['page'] or it['col']!=t['col'] or it['t'] in SMALL|MAZE: continue
        if it['x0']==t['x0'] and it['y0']==t['y0']: continue
        d=gap(it,t)
        if best is None or d<best[0]: best=(d,it)
    if best and best[0]<=20:
        merges.append(((t['page'],t['x0'],t['y0']),(best[1]['page'],best[1]['x0'],best[1]['y0']),best[0],t['t'],best[1]['t']))
for m in merges: print(m)
json.dump([[list(a),list(b)] for a,b,_,_,_ in merges],open('work/merges_auto.json','w'))
print(len(ins),len(merges))
