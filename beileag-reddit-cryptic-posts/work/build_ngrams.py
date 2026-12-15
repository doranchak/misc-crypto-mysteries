# Build char 2/3/4-gram log-prob tables (alphabet a-z, space, '.', ',') from local English text
import re,gzip,json,math,pickle,collections,sys
src='/private/tmp/claude-501/s/810674990304/scratchpad/corp/misc/'
texts=[open(src+'pg10.txt',encoding='utf-8',errors='ignore').read()[:2500000], open(src+'pg246.txt',encoding='utf-8',errors='ignore').read()]
n=0
with gzip.open(src+'gutenberg-poetry-v001.ndjson.gz','rt') as f:
    buf=[]
    for line in f:
        buf.append(json.loads(line)['s']); n+=1
        if n>300000: break
texts.append(' '.join(buf))
T=' '.join(texts).lower()
T=re.sub(r'[;:!?]', '.', T)
T=re.sub(r'[^a-z .,]+',' ',T)
T=re.sub(r' +',' ',T)
T=re.sub(r' ([.,])',r'\1',T)
print(len(T))
A='abcdefghijklmnopqrstuvwxyz .,'
tabs={}
for k in (2,3,4):
    c=collections.Counter(T[i:i+k] for i in range(len(T)-k))
    tot=sum(c.values())
    tabs[k]={g:math.log10(v/tot) for g,v in c.items()}
    tabs[str(k)+'floor']=math.log10(0.01/tot)
pickle.dump(tabs,open('ngrams.pkl','wb'))
