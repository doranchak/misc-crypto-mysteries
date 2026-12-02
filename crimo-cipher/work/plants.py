import json, random, re, string, sys, collections
sys.path.insert(0,'.')
from fingerprint import fingerprint
rng=random.Random(47)
N=29411
crimo=json.load(open('corrected.json'))['digits']
# --- plaintext: prose paragraphs from the English corpus
raw=open('/Users/doranchak/projects/github/misc-crypto-mysteries/tibia-469-language/work/en_corpus.txt').read()
ws_=raw.split(); paras=[' '.join(ws_[i:i+80]) for i in range(0,len(ws_),80)]
FW={'THE','OF','AND','TO','A','IN','IS','THAT','IT','WAS','HE','I','FOR','WITH','AS','HIS','ON','BE','AT','BY'}
good=[]
for p in paras:
    w=re.findall(r'[A-Za-z]+',p.upper())
    if w and sum(x in FW for x in w)/len(w)>=0.25: good.append(' '.join(w))
text=' '.join(good)
letters=text.replace(' ','')
print('plaintext letters available', len(letters), file=sys.stderr)
FREQ=collections.Counter(letters)
def fit(d): 
    assert len(d)>=N, (len(d)); return d[:N]
MORSE={'A':'.-','B':'-...','C':'-.-.','D':'-..','E':'.','F':'..-.','G':'--.','H':'....','I':'..','J':'.---','K':'-.-','L':'.-..','M':'--','N':'-.','O':'---','P':'.--.','Q':'--.-','R':'.-.','S':'...','T':'-','U':'..-','V':'...-','W':'.--','X':'-..-','Y':'-.--','Z':'--..'}
def a1z26(t=letters): return ''.join('%02d'%(ord(c)-64) for c in t)
def homophonic100(t=letters):
    codes=list(range(100)); rng.shuffle(codes)
    tot=sum(FREQ.values()); alloc={c:1 for c in string.ascii_uppercase}; left=100-26
    for c,v in sorted(FREQ.items(), key=lambda x:-x[1]):
        k=round(v/tot*100)-1
        k=max(0,min(k,left)); alloc[c]+=k; left-=k
    alloc['E']+=left
    m={}; i=0
    for c in string.ascii_uppercase: m[c]=codes[i:i+alloc[c]]; i+=alloc[c]
    return ''.join('%02d'%rng.choice(m[c]) for c in t)
def checkerboard(t=letters):
    alpha=list('ETAONRISHDLFCMUGYPWBVKJXQZ.'); key=alpha[:]; rng.shuffle(key)
    top=key[:8]; blanks=[2,6]; m={}; k=0
    for col in range(10):
        if col in blanks: continue
        m[top[k]]=str(col); k+=1
    rest=key[8:]; k=0
    for b in blanks:
        for col in range(10):
            if k<len(rest): m[rest[k]]=f'{b}{col}'; k+=1
    return ''.join(m[c] for c in t)
def ascii3(t=text): return ''.join('%03d'%ord(c) for c in t.lower())
def pollux(t=text):
    d=list('0123456789'); rng.shuffle(d); sets={'.':d[:3],'-':d[3:6],'x':d[6:]}
    ms='x'.join(MORSE[c] if c!=' ' else 'x' for c in t)
    return ''.join(rng.choice(sets[s]) for s in ms)
def morbit(t=text):
    ms='x'.join(MORSE[c] if c!=' ' else 'x' for c in t)+'x'
    if len(ms)%2: ms+='x'
    pairs=[a+b for a in '.-x' for b in '.-x']; dig=list('123456789'); rng.shuffle(dig); m=dict(zip(pairs,dig))
    return ''.join(m[ms[i:i+2]] for i in range(0,len(ms),2))
def nihilist(t=letters, key='ARCTURUS'):
    sq='ABCDEFGHIKLMNOPQRSTUVWXYZ'; pos={c:(i//5+1)*10+(i%5+1) for i,c in enumerate(sq)}; pos['J']=pos['I']
    return ''.join(str(pos[c]+pos[key[i%len(key)]]) for i,c in enumerate(t))
def t9(t=text):
    keys={'2':'ABC','3':'DEF','4':'GHI','5':'JKL','6':'MNO','7':'PQRS','8':'TUV','9':'WXYZ','0':' '}
    m={c:k for k,v in keys.items() for c in v}; return ''.join(m[c] for c in t)
def grid(R=20, C=20):  # word-search-like grid: uniform random filler letters
    return [[rng.choice(string.ascii_uppercase) for _ in range(C)] for _ in range(R)]
G=grid()
def ws_coords(t=letters):
    cells=collections.defaultdict(list)
    for r,row in enumerate(G):
        for c,ch in enumerate(row): cells[ch].append((r,c))
    return ''.join('%02d%02d'%rng.choice(cells[ch]) for ch in t if cells[ch])
def ws_polybius10(t=letters):
    cells=collections.defaultdict(list)
    for r in range(10):
        for c in range(10): cells[G[r][c]].append((r,c))
    return ''.join('%d%d'%rng.choice(cells[ch]) for ch in t if cells[ch])
KEYSTREAM=''.join(''.join(r) for r in G)*200
def ws_otp_mod10(t=letters):
    p=a1z26(t); k=''.join(str((ord(c)-64)%10) for c in KEYSTREAM)
    return ''.join(str((int(x)+int(y))%10) for x,y in zip(p,k))
def ws_running_key(t=letters):
    return ''.join('%02d'%((ord(c)+ord(k)-130)%26+1) for c,k in zip(t,KEYSTREAM))
def book_index(t=letters):
    books=[grid(rng.choice([16,18,23]),rng.choice([16,18,23])) for _ in range(35)]
    where=collections.defaultdict(list)
    for b,g in enumerate(books):
        for r,row in enumerate(g):
            for c,ch in enumerate(row): where[ch].append((b+1,r+1,c+1))
    return ''.join('%02d%02d%02d'%rng.choice(where[ch]) for ch in t)
def vig_47_23_115(t=letters):
    p=a1z26(t); k='4723115'
    return ''.join(str((int(x)+int(k[i%len(k)]))%10) for i,x in enumerate(p))
def uniform(): return ''.join(rng.choice('0123456789') for _ in range(N))
def shuffled():
    L=list(crimo); rng.shuffle(L); return ''.join(L)
def markov2():
    c=collections.defaultdict(collections.Counter)
    for i in range(2,len(crimo)): c[crimo[i-2:i]][crimo[i]]+=1
    out=crimo[:2]
    while len(out)<N:
        d=c[out[-2:]]; ks=list(d); out+=rng.choices(ks,weights=[d[k] for k in ks])[0]
    return out
PLANTS=[('Arcturus (Crimo)', lambda: crimo),
        ('A1Z26, 2 digits per letter', a1z26), ('Homophonic, 100 two-digit codes', homophonic100),
        ('Straddling checkerboard', checkerboard), ('ASCII decimal, 3 digits', ascii3),
        ('Pollux (Morse, 3 digit sets)', pollux), ('Morbit (Morse pairs)', morbit),
        ('Nihilist, key ARCTURUS', nihilist), ('T9 phone keypad', t9),
        ('Vigenère of A1Z26, key 4723115', vig_47_23_115),
        ('Word-search coordinates (row,col)', ws_coords), ('Word-search 10×10 as Polybius', ws_polybius10),
        ('Word-search letters as one-time pad', ws_otp_mod10), ('Word-search running key', ws_running_key),
        ('Book index (puzzle,row,col)', book_index),
        ('Uniform random digits', uniform), ('Arcturus shuffled', shuffled), ('Markov order-2 imitation of Arcturus', markov2)]
if __name__=='__main__':
    res=[]
    for name,f in PLANTS:
        d=fit(f()); fp=fingerprint(d); fp['name']=name; res.append(fp)
        print(name, {k:(round(v,3) if isinstance(v,float) else v) for k,v in fp.items() if k!='name'}, flush=True)
    json.dump(res, open('plants_results.json','w'), indent=1)
