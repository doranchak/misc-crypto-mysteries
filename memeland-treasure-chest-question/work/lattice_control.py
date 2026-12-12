# word list: Norvig count_1w.txt (https://norvig.com/ngrams/count_1w.txt), path given as argv[1]
# Null control for the key-free lattice: for random ciphertext words of the same lengths,
# how often does the 2^n lattice contain a common English word (top-50k)?
import itertools, random, sys
words=[l.split('\t')[0] for l in open(sys.argv[1])][:50000]
ws=set(words)
def cands(c):
    i=ord(c)-97
    base,j=(13,i) if i<13 else (0,i-13)
    return [chr(97+base+(j-1)%13), chr(97+base+(j+1)%13)]
def hits(w):
    return [s for s in (''.join(t) for t in itertools.product(*[cands(ch) for ch in w])) if s in ws]
C='tak yzbm hdqoeifs ovsgf zds gsqm wm ysnqxzbp'
print('real:',[ (w,hits(w)[:3]) for w in C.split()])
random.seed(7)
for L in [5,8]:
    N=2000;k=0
    for _ in range(N):
        w=''.join(random.choice('abcdefghijklmnopqrstuvwxyz') for _ in range(L))
        if hits(w): k+=1
    print(f'random {L}-letter cipher words with any top-50k word in lattice: {k}/{N} = {k/N:.3f}')
