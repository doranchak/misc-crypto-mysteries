# Duman-style generator, allocation rule inferred from both of his 2012 ciphers:
# avg = len(pt) // M ; k_l = max(1, count_l // avg) ; leftover symbols go to the largest remainders
# (count_l/avg - floor), ties -> larger count ; symbols assigned to letters in alphabetical order,
# each letter cycles through its homophones.
import collections
def make_key(pt, M):
    cnt=collections.Counter(pt); letters=sorted(cnt); avg=len(pt)//M
    k={l:max(1,cnt[l]//avg) for l in letters}
    rem=sorted([l for l in letters if cnt[l]>=avg], key=lambda l:(-(cnt[l]%avg), -cnt[l]))
    i=0
    while sum(k.values())<M:
        k[rem[i]]+=1; i+=1
    start={}; s=0
    for l in letters: start[l]=s; s+=k[l]
    return k,start
def encipher(pt,M):
    k,start=make_key(pt,M); used=collections.Counter(); out=[]
    for ch in pt: out.append(start[ch]+used[ch]%k[ch]); used[ch]+=1
    return out,k,start
if __name__=='__main__':
    pt=open('plaintext.txt').read().strip()
    h1,k,start=encipher(pt,44)
    c=[int(x) for x in open('cipher.num').read().split()]
    key=(10,49,51,29,26,25)
    h2=[(v+key[i%6])%57 for i,v in enumerate(h1)]
    print('challenge reproduced exactly:', h2==c)
    t=open('../results/test2012_solve.txt').read().split('\n')[1][6:].strip()
    h1t,_,_=encipher(t,48)
    ct=[int(x) for x in open('test_cipher_2012-09-10.num').read().split()]
    print('2012-09-10 test cipher reproduced exactly:', h1t==ct)
    print(''.join(chr(65+x) for x in h2[:17]))
