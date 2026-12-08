import pickle,random,collections,re,sys
SP=sys.argv[1]
seq=pickle.load(open('work/seq.pkl','rb'))
SMALL={45,3,37,0,9,11,16,29,40,63,68,13}
full=[it['t'] for it in seq]
big=[t for t in full if t not in SMALL]
# row-reversed variant: within rows right-to-left
rows=collections.OrderedDict()
for it in seq: rows.setdefault((it['page'],it['col'],it['row']),[]).append(it['t'])
rowrev=[t for r in rows.values() for t in r[::-1]]
def w(name,s): open(f'{SP}/hs/{name}.txt','w').write(' '.join(map(str,s)))
w('full',full); w('full_rev',full[::-1]); w('big',big); w('big_rev',big[::-1]); w('rowrev',rowrev)
# controls from Hubris paper
txt=re.sub('[^A-Z]','',open('source/hubris_paper.txt').read().upper())
rng=random.Random(5)
st=rng.randrange(0,len(txt)-6000)
def control(n,ns,mode):
    pt=txt[st:st+n]; f=collections.Counter(pt)
    # allocate ns homophones proportional to freq (>=1 each present letter)
    letters=sorted(f,key=lambda c:-f[c]); alloc={c:1 for c in letters}
    while sum(alloc.values())<ns:
        c=max(letters,key=lambda c:f[c]/alloc[c]); alloc[c]+=1
    syms=list(range(ns)); rng.shuffle(syms); hom={};k=0
    for c in letters: hom[c]=syms[k:k+alloc[c]]; k+=alloc[c]
    ptr=collections.Counter(); out=[]
    for ch in pt:
        if mode=='cycle': out.append(hom[ch][ptr[ch]%len(hom[ch])]); ptr[ch]+=1
        else: out.append(rng.choice(hom[ch]))
    return out
w('ctl_full_cycle',control(len(full),186,'cycle'))
w('ctl_full_rand',control(len(full),186,'rand'))
w('ctl_big_cycle',control(len(big),174,'cycle'))
print(len(full),len(set(full)),len(big),len(set(big)))
