"""IC of candidate hidden layers (prints statistics only)."""
import os, collections, itertools, random
root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
s = open(os.path.join(root,'results','ciphertext.txt')).read().strip()
runs = [''.join(g) for k,g in itertools.groupby(s, key=lambda c: c.isdigit())]
def ic(seq):
    c=collections.Counter(seq); n=len(seq)
    return sum(v*(v-1) for v in c.values())/(n*(n-1)) if n>1 else 0
layers = {
 'letters, case-folded': [c.lower() for c in s if c.isalpha()],
 'uppercase only': [c for c in s if c.isupper()],
 'lowercase only': [c for c in s if c.islower()],
 'all non-digits': [c for c in s if not c.isdigit()],
 'first char of every run': [r[0] for r in runs],
 'last char of every run': [r[-1] for r in runs],
 'first char of non-digit runs': [r[0] for r in runs[0::2]],
}
random.seed(3)
for k,v in layers.items():
    # null: same length, uniform over the observed alphabet size
    alph=sorted(set(v)); sims=[ic([random.choice(alph) for _ in v]) for _ in range(2000)]
    print(f'{k:30s} n={len(v):3d} alph={len(alph):3d} IC={ic(v):.4f}  uniform-null mean={sum(sims)/len(sims):.4f}  English-letters~0.066')
# bigram repeats in the case-folded letter layer (any word-like structure?)
L=''.join(layers['letters, case-folded'])
bg=collections.Counter(L[i:i+2] for i in range(len(L)-1))
print('letter-layer repeated bigrams:', sum(1 for v in bg.values() if v>1))
