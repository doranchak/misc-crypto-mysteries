# word list: Norvig count_1w.txt (https://norvig.com/ngrams/count_1w.txt), path given as argv[1]
# Key-free decryption: under the two-row (Porta-style) model every ciphertext letter
# has exactly two possible plaintext letters: the letter in the other row of
#   A B C D E F G H I J K L M
#   N O P Q R S T U V W X Y Z
# one step left or right (wrapping inside the row). List dictionary words in each lattice.
import itertools, sys
C='tak yzbm hdqoeifs ovsgf zds gsqm wm ysnqxzbp'
freq={}
for line in open(sys.argv[1]):
    w,n=line.split('\t'); freq[w]=int(n)
def cands(c):
    i=ord(c)-97
    if i<13: base=13; j=i            # cipher in top row -> plaintext in bottom row
    else: base=0; j=i-13
    return [chr(97+base+(j-1)%13), chr(97+base+(j+1)%13)]
out=[]
for w in C.split():
    opts=[cands(ch) for ch in w]
    words=[]
    for t in itertools.product(*opts):
        s=''.join(t)
        if s in freq: words.append((freq[s],s))
    words.sort(reverse=True)
    out.append((w,opts,words))
    print(f"{w:10s} lattice={2**len(w):4d}  dictionary words: {[(s,f) for f,s in words[:6]]}")
import json
json.dump([{'cipher':w,'options':[''.join(o) for o in opts],'words':[[s,f] for f,s in words]} for w,opts,words in out],open(sys.argv[2],'w'),indent=1)
