import random, sys, unicodedata
text = sys.argv[1]; seed = int(sys.argv[2])
def norm(w):
    w = unicodedata.normalize('NFD', w.lower()); return ''.join(c for c in w if unicodedata.category(c) != 'Mn').replace('ς','σ')
words = [norm(w) for w in text.split()]
letters = sorted(set(''.join(words)))
random.seed(seed); sym = random.sample('ABCDEFGHIJKLMNOPQRSTUVWXYZ', len(letters))
m = dict(zip(letters, sym))
print(' '.join(''.join(m[c] for c in w) for w in words))
