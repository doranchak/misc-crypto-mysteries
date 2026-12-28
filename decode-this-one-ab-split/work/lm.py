import numpy as np, re, os, pickle
ALPH = 'abcdefghijklmnopqrstuvwxyz #'
IDX = {c:i for i,c in enumerate(ALPH)}
def norm(s):
    out=[]
    for c in s.lower():
        if c in IDX and c!='#': out.append(c)
        elif c.isspace(): out.append(' ')
        else: out.append('#')
    return ''.join(out)
def build(path, n=4):
    t = open(path,encoding='utf-8',errors='replace').read()
    t = re.sub(r'\s+',' ',norm(t))
    a = np.array([IDX[c] for c in t],dtype=np.int64)
    K=len(ALPH)
    tabs=[]
    for k in range(1,n+1):
        code=np.zeros(len(a)-k+1,dtype=np.int64)
        for j in range(k): code=code*K+a[j:len(a)-k+1+j]
        c=np.bincount(code,minlength=K**k).astype(np.float64)
        tabs.append(c)
    return tabs
_cache='lm4.pkl'
if os.path.exists(_cache): TABS=pickle.load(open(_cache,'rb'))
else:
    TABS=build(os.path.join(os.path.dirname(__file__) or '.','lm','en_small.txt')); pickle.dump(TABS,open(_cache,'wb'))
K=len(ALPH)
# interpolated 4-gram log prob table
def mk():
    c1,c2,c3,c4=TABS
    p1=(c1+1)/(c1.sum()+K)
    p2=(c2.reshape(K,K)+0.0); p2=p2/np.maximum(p2.sum(1,keepdims=True),1)
    p3=c3.reshape(K*K,K); p3=p3/np.maximum(p3.sum(1,keepdims=True),1)
    p4=c4.reshape(K*K*K,K); p4=p4/np.maximum(p4.sum(1,keepdims=True),1)
    L=np.zeros((K,K,K,K))
    P1=p1[None,None,None,:]; P2=p2[None,None,:,:]; P3=p3.reshape(K,K,K)[None,:,:,:]; P4=p4.reshape(K,K,K,K)
    L=np.log(0.4*P4+0.3*P3+0.2*P2+0.1*P1)
    return L
L4=mk()
def score(s):
    s=norm(s); a=[IDX[c] for c in '  '+s if c in IDX]
    a=[IDX[' ']]*1+a
    tot=0.0
    for i in range(3,len(a)): tot+=L4[a[i-3],a[i-2],a[i-1],a[i]]
    return tot/max(1,len(a)-3)
