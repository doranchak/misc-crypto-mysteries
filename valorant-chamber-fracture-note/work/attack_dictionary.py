import os
import numpy as np, json, re, sys
W=os.path.join(os.path.dirname(os.path.abspath(__file__)),'data')
Q={l:np.load(f'{W}/quad_{l}.npy').astype(np.float64) for l in ('fr','en')}
CTS={'ii':'UGZXEIFXNSDHMURFRGXAIITSOMZMGHFEN','u':'UGZXEIFXNSDHMURFRGXAUITSOMZMGHFEN'}
keys=set()
for l in ('fr','en'):
    for w,c in json.load(open(f'{W}/words_{l}.json')):
        if 2<=len(w)<=20: keys.add(w)
for line in open('/usr/share/dict/words'):
    w=re.sub('[^A-Z]','',line.upper())
    if 2<=len(w)<=20: keys.add(w)
theme='CHAMBER VINCENT FABRON VINCENTFABRON FRACTURE VALORANT KINGDOM LEGION TOURDEFORCE HEADHUNTER RENDEZVOUS TRADEMARK MARSHAL OPERATOR SPIKE RADIANT RADIANITE PROTOCOL SCION ALPHA OMEGA MIRROR EARTH ALPHAEARTH OMEGAEARTH KAYO BRIMSTONE VIPER SAGE SOVA JETT CYPHER PHOENIX OMEN RAZE BREACH KILLJOY SKYE REYNA YORU ASTRA NEON FADE HARBOR GEKKO DEADLOCK ISO CLOVE VYSE TEJO WAYLAY ASCENT BIND HAVEN SPLIT ICEBOX BREEZE PEARL LOTUS SUNSET ABYSS RIOT RIOTGAMES PARIS FRANCE MONSIEUR MADEMOISELLE BONJOUR TACTIQUE ELEGANCE ELEGANT GENTLEMAN CHAMBRE KINGDOMCORP CHAMBERS DESIGNER WEAPON WEAPONS GUN GUNS ARMES ARME SECRET SECRETS CODE CLE CLEF'.split()
keys.update(theme)
keys=sorted(keys)
print('keys',len(keys),file=sys.stderr)
def score(P,l):
    k=((P[:,:-3]*26+P[:,1:-2])*26+P[:,2:-1])*26+P[:,3:]
    return Q[l][k].mean(1)
res=[]
for ctn,ct in CTS.items():
    C=np.array([ord(c)-65 for c in ct])
    n=len(C)
    # build key matrix in chunks by length
    bylen={}
    for k in keys: bylen.setdefault(len(k),[]).append(k)
    for L,ks in bylen.items():
        K=np.array([[ord(c)-65 for c in k] for k in ks])
        Kf=np.tile(K,(1,n//L+1))[:,:n]
        for var,P in (('vig',(C-Kf)%26),('beau',(Kf-C)%26),('varb',(C+Kf)%26)):
            for l in ('fr','en'):
                s=score(P,l)
                top=np.argsort(-s)[:15]
                for i in top: res.append((s[i],l,var,ctn,ks[i],''.join(chr(65+x) for x in P[i])))
res.sort(reverse=True)
seen=set()
for r in res:
    if (r[1],r[4],r[2]) in seen: continue
    seen.add((r[1],r[4],r[2]))
    print('%.3f %s %s %s %-16s %s'%r)
    if len(seen)>60: break
