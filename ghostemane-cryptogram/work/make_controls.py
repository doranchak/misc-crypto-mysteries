import random, re, sys
txt=open('/Users/doranchak/projects/github/misc-crypto-mysteries/(unresolved)/tibia-469-language/work/en_corpus.txt',errors='ignore').read()
words=re.findall(r"[A-Za-z]+",txt)
FW={'THE','OF','AND','TO','A','IN','IS','IT','THAT','I','YOU','WAS','HE','FOR','ON','WITH','AS','MY','ME','BE'}
random.seed(int(sys.argv[1]) if len(sys.argv)>1 else 1)
FREQ={'E':12.7,'T':9.1,'A':8.2,'O':7.5,'I':7.0,'N':6.7,'S':6.3,'H':6.1,'R':6.0,'D':4.3,'L':4.0,'C':2.8,'U':2.8,'M':2.4,'W':2.4,'F':2.2,'G':2.0,'Y':2.0,'P':1.9,'B':1.5,'V':1.0,'K':0.8,'J':0.15,'X':0.15,'Q':0.1,'Z':0.07}
out=[]
k=0
while len(out)<10:
    i=random.randrange(len(words)-200)
    w=[x.upper() for x in words[i:i+160]]
    s=''.join(w)
    if sum(x in FW for x in w)/len(w)<0.25: continue
    s=s[:625]
    if len(s)<625: continue
    # allocate 68 homophones ~ proportional to freq, at least 1 each
    letters=sorted(set(s))
    alloc={l:1 for l in letters}
    rest=68-len(letters)
    tot=sum(FREQ[l] for l in letters)
    for _ in range(rest):
        l=max(letters,key=lambda l: FREQ[l]/tot*625/alloc[l]); alloc[l]+=1
    syms=list(range(68)); random.shuffle(syms)
    hom={};j=0
    for l in letters: hom[l]=syms[j:j+alloc[l]]; j+=alloc[l]
    mode=k%2  # 0 random homophone choice, 1 cycling
    cyc={l:0 for l in letters}
    ct=[]
    for ch in s:
        if mode==0: ct.append(random.choice(hom[ch]))
        else: ct.append(hom[ch][cyc[ch]%len(hom[ch])]); cyc[ch]+=1
    open(f'ctl{k}.txt','w').write(' '.join(map(str,ct))+'\n')
    open(f'ctl{k}.pt','w').write(s+'\n')
    out.append(s); k+=1
print('made',k)
