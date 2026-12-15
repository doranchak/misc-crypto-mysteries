import math,re,collections
def build(path='/private/tmp/claude-501/s/698599058578/scratchpad/lw/dl/wp.txt'):
    t=re.sub('[^A-Z]','',open(path,encoding='utf-8',errors='ignore').read().upper())
    c=collections.Counter(t[i:i+4] for i in range(len(t)-3))
    tot=sum(c.values())
    lp={k:math.log10(v/tot) for k,v in c.items()}
    floor=math.log10(0.01/tot)
    return lp,floor
LP,FLOOR=build()
def score(s):
    return sum(LP.get(s[i:i+4],FLOOR) for i in range(len(s)-3))
