import numpy as np, os, json
D=os.path.dirname(os.path.abspath(__file__))
Q=np.load(os.path.join(D,'quad_en.npy'))
def load_parts():
    d=json.load(open(os.path.join(D,'..','src','post.json')))['data'][0]['selftext']
    lines=[l for l in d.split('\n') if l.strip()]
    parts=[l.split('. ',2)[-1].strip().split() for l in lines[2:]]
    return parts
def toidx(s): return np.frombuffer(s.upper().encode(),dtype=np.uint8).astype(np.int64)-65
def qs(a):
    a=np.asarray(a)
    if len(a)<4: return -99.0
    k=((a[:-3]*26+a[1:-2])*26+a[2:-1])*26+a[3:]
    return float(Q[k].mean())
def vdec(c,k,mode='vig'):
    out=[]
    for i,x in enumerate(c.upper()):
        a=ord(x)-65; b=ord(k.upper()[i%len(k)])-65
        if mode=='vig': p=(a-b)%26
        elif mode=='beau': p=(b-a)%26
        else: p=(a+b)%26  # variant beaufort
        out.append(chr(p+65))
    return ''.join(out)
