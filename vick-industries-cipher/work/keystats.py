import pickle,json,collections
A=pickle.load(open('work/final_align.pkl','rb'))
order=A['order']; key={int(k):v for k,v in json.load(open('work/key_final.json')).items()}
toks=[u for u in order if not u['null']]
nulls=[u for u in order if u['null']]
cnt=collections.Counter(u['t'] for u in toks)
byL=collections.defaultdict(list)
for t,l in key.items(): byL[l].append(t)
tot=0
for l in sorted(byL):
    ts=sorted(byL[l],key=lambda t:-cnt[t]); n=sum(cnt[t] for t in ts); tot+=n
    print(l,'homophones',len(ts),'occ',n,[cnt[t] for t in ts])
print('letter types',len(key),'tokens',tot)
nc=collections.Counter(u['t'] for u in nulls)
print('null types',len(nc),'null tokens',len(nulls)); print(nc.most_common())
# cycling: for each letter, sequence of homophones in plaintext order
print('--- homophone sequences (plaintext order) for E,T,O ---')
for l in 'ETOAN':
    s=[u['t'] for u in toks if key.get(u['t'])==l]
    hs=sorted(set(s)); idx={h:i for i,h in enumerate(hs)}
    print(l,''.join('abcdefghijklmnopqrstuvwxyz'[idx[x]] for x in s[:80]))
