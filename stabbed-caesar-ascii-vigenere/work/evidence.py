"""Controls/evidence for the three layers. Usage: python3 -I evidence.py ../results/posts.json"""
import json, re, sys
EN = [8.17,1.49,2.78,4.25,12.70,2.23,2.02,6.09,6.97,0.15,0.77,4.03,2.41,6.75,7.51,1.93,0.10,5.99,6.33,9.06,2.76,0.98,2.36,0.15,1.97,0.07]
def chi2(s):
    s=[c for c in s.upper() if c.isalpha()]; n=len(s)
    cnt=[0]*26
    for c in s: cnt[ord(c)-65]+=1
    return sum((cnt[i]-n*EN[i]/100)**2/(n*EN[i]/100) for i in range(26))
def shift(s,k):
    return ''.join(chr((ord(c)-97+k)%26+97) if c.islower() else chr((ord(c)-65+k)%26+65) if c.isupper() else c for c in s)
d=json.load(open(sys.argv[1]))
st=[p for p in d['data'] if p['id']=='1yj997k'][0]['selftext']
prose=st.split('(87)')[0]
out={}
# Layer 1: chi-square of prose for every decryption shift
l1=[(k,round(chi2(shift(prose,-k)),1)) for k in range(26)]
out['layer1_chi2_by_encryption_shift']=l1
best=sorted(l1,key=lambda t:t[1])[:3]
print('Layer 1 best encryption shifts (chi2):',best)
# 'zexo' marker check: which shift maps 'char' -> 'zexo'
print('char->zexo shift:',[k for k in range(26) if shift('char',k)=='zexo'])
L1=shift(st,-23)
L2=re.sub(r'char\((\d+)\)',lambda m:chr(int(m.group(1))),L1).replace(' ',' ')
codes=[int(x) for x in re.findall(r'\((\d+)\)',L1)]
print('ASCII codes: n=%d min=%d max=%d (all in 65..90 = A-Z: %s)'%(len(codes),min(codes),max(codes),all(65<=c<=90 for c in codes)))
ct=L2.split('LAYER ONE ')[1].strip() if 'LAYER ONE ' in L2 else None
ct=re.sub(r'\s+',' ',L2.split('LAYER   ONE')[-1]).strip() if ct is None else ct
ct=re.sub(r'\s+',' ',ct)
letters=[c for c in ct if c.isalpha()]
print('Layer 3 letters:',len(letters))
def ic(seq):
    n=len(seq)
    if n<2: return 0
    from collections import Counter
    return sum(v*(v-1) for v in Counter(seq).values())/(n*(n-1))
icp=[]
for p in range(1,15):
    cols=[letters[i::p] for i in range(p)]
    icp.append((p,round(sum(ic(c) for c in cols)/p,4)))
out['layer3_ic_by_period']=icp
print('Layer 3 mean column IC by period:',icp)
# chi-square key recovery at period 7
key=''
for i in range(7):
    col=''.join(letters[i::7])
    k=min(range(26),key=lambda k:chi2(shift(col,-k)))
    key+=chr(65+k)
print('Per-column chi2 key guess at period 7:',key,' (true key OKUGOOD)')
out['layer3_chi2_key_guess_p7']=key
caps=''.join(c for c in shift(prose,-23) if c.isupper())
print('Capitals in layer-1 plaintext:',caps)
def vig(ct,key):
    o=[];i=0
    for c in ct:
        if c.isalpha(): o.append(chr((ord(c)-ord(key[i%len(key)]))%26+65)); i+=1
        else: o.append(c)
    return ''.join(o)
pt=vig(ct,caps)
out.update(layer1=L1[:L1.index('(87)')],layer2=L2,layer3_ct=ct,key=caps,plaintext=pt)
json.dump(out,open('../results/evidence.json','w'),indent=1)
print('Final:',pt)
