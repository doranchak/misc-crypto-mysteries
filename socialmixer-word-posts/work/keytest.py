import json, sys, itertools
val = json.load(open(sys.argv[1]))
W = sorted(val, key=lambda w: val[w])
def inv(key):
    ks = [key(w) for w in W]
    return sum(1 for i in range(len(ks)) for j in range(i + 1, len(ks)) if ks[i] > ks[j])
V = 'aeiouy'
keys = {
 'lower': lambda w: w.lower(),
 'ascii': lambda w: w,
 'swapcase': lambda w: w.swapcase(),
 'reverse': lambda w: w.lower()[::-1],
 'rot1': lambda w: w.lower()[1:] + w.lower()[0],
 'len_lower': lambda w: (len(w), w.lower()),
 'first_len': lambda w: (w[0].lower(), len(w), w.lower()),
 'first_last': lambda w: (w[0].lower(), w[-1].lower(), w.lower()),
 'novowel': lambda w: w[0].lower() + ''.join(ch for ch in w.lower()[1:] if ch not in V),
 'sortedletters': lambda w: ''.join(sorted(w.lower())),
 'first+sorted': lambda w: w[0].lower() + ''.join(sorted(w.lower()[1:])),
 'case_lower': lambda w: (w.isupper(), w[0].isupper(), w.lower()),
}
print(len(W), 'pairs', len(W) * (len(W) - 1) // 2)
for k, f in keys.items(): print(f'{k:14s}', inv(f))
