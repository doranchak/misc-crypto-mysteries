import random, re, sys
sys.path.insert(0,'.')
from gen import encipher
txt=open('/private/tmp/claude-501/s/698599058578/scratchpad/duman/en_corpus.txt').read()
words=re.findall(r"[A-Za-z]+", txt)
FW=set('the of and to in a is that it was he for with as his on be at by i this had not are but from or have an they which you were her she there all we'.split())
random.seed(int(sys.argv[1]) if len(sys.argv)>1 else 7)
out=[]
while len(out)<int(sys.argv[2] if len(sys.argv)>2 else 20):
    i=random.randrange(len(words)-200)
    seg=words[i:i+120]
    fw=sum(1 for w in seg if w.lower() in FW)/len(seg)
    if fw<0.3: continue
    pt=''.join(seg).lower()[:340]
    if len(pt)<340: continue
    out.append(pt)
for pt in out: print(pt)
