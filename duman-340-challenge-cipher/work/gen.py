# Replica of Duman's 2012 homophonic generator as inferred from his 2012-09-10 test cipher:
# homophone counts ~ proportional to letter frequency in the plaintext, symbols assigned in
# alphabetical order of letters (contiguous runs), each letter cycles through its homophones.
import collections
def make_key(pt, M):
    cnt=collections.Counter(pt); letters=sorted(cnt)
    n=len(pt)
    # largest remainder with min 1
    quota={l: cnt[l]*M/n for l in letters}
    k={l: max(1,int(quota[l])) for l in letters}
    while sum(k.values())<M:
        l=max(letters, key=lambda l: quota[l]-k[l]); k[l]+=1
    while sum(k.values())>M:
        l=max([l for l in letters if k[l]>1], key=lambda l: k[l]-quota[l]); k[l]-=1
    start={}; s=0
    for l in letters: start[l]=s; s+=k[l]
    return k,start
def encipher(pt, M):
    k,start=make_key(pt,M); used=collections.Counter(); out=[]
    for ch in pt:
        out.append(start[ch]+used[ch]%k[ch]); used[ch]+=1
    return out,k,start
