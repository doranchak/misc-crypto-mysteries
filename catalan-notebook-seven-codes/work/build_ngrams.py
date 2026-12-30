import gzip,unicodedata,re,math,collections,pickle
def norm(s):
    s=s.replace('l·l','ll').replace('L·L','LL').replace('´','')
    s=''.join(c for c in unicodedata.normalize('NFD',s) if unicodedata.category(c)!='Mn')
    s=s.upper()
    s=re.sub(r"[^A-Z]+",' ',s)
    return s
q=collections.Counter(); uni=collections.Counter(); wc=collections.Counter()
n=0
for line in gzip.open('../dl/ca_subs.txt.gz','rt',encoding='utf-8',errors='ignore'):
    t=' '+norm(line).strip()+' '
    t=re.sub(' +',' ',t)
    for i in range(len(t)-3): q[t[i:i+4]]+=1
    for w in t.split(): wc[w]+=1
    for c in t:
        if c!=' ': uni[c]+=1
    n+=1
tot=sum(q.values())
pickle.dump({'q':dict(q),'tot':tot,'uni':dict(uni),'wc':dict(wc)},open('ca_stats.pkl','wb'))
print(n,tot,uni.most_common(26))
