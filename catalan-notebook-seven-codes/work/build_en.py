import gzip,re,collections,pickle,zlib
q=collections.Counter();wc=collections.Counter()
d=zlib.decompressobj(16+zlib.MAX_WBITS)
data=open('../dl/en_subs.txt.gz','rb').read()
txt=d.decompress(data).decode('utf-8','ignore')
lines=txt.split('\n')[:3000000]
for line in lines:
    t=' '+re.sub(' +',' ',re.sub('[^A-Z]+',' ',line.upper())).strip()+' '
    for i in range(len(t)-3): q[t[i:i+4]]+=1
    for w in t.split(): wc[w]+=1
pickle.dump({'q':dict(q),'tot':sum(q.values()),'wc':dict(wc)},open('en_stats.pkl','wb'))
print(len(lines),sum(q.values()))
