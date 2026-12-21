import json, re, numpy as np, string
L=open('results/ciphertext_AZ.txt').read()
paras=[p for p in L.split('\n') if p.strip()]
# sigma^-1 : number (1..26) -> letter, via increasing-step elimination
def elim():
    letters=list(string.ascii_uppercase); out=[]; pos=0; step=1
    # pointer at A (not removed); count step letters forward among remaining, remove
    cur=0
    while len(letters)>1:
        cur=(cur+step)%len(letters)
        out.append(letters.pop(cur)); step+=1
        cur-=1  # pointer stays on the letter before the removed one's position
    out.append(letters[0]); return ''.join(out)
seq=elim(); print('elimination order', seq)
num2let={i+1:seq[i] for i in range(26)}
let2num={v:k for k,v in num2let.items()}
def dec(text,key,use_sigma=True,phase=0):
    out=[];j=phase
    for c in text:
        if c.isalpha():
            x=(ord(c)-ord(key[j%len(key)]))%26; j+=1
            out.append(num2let[x+1] if use_sigma else chr(65+x))
        else: out.append(c)
    return ''.join(out)
print(dec(paras[1],'VIGENERE'))
words4=paras[4].split()
mx=max(len(re.sub('[^A-Z]','',w)) for w in words4)
cands=[re.sub('[^A-Z]','',w) for w in words4 if len(re.sub('[^A-Z]','',w))==mx]
print('longest in para4:',mx,cands)
key=cands[0]
tail='\n'.join(paras[5:])
for ph in (0,):
    print(dec(tail,key,True)); print(dec(tail,key,False))
