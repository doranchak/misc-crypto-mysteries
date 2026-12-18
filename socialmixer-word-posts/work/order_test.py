import sys, json, collections
sys.path.insert(0, 'work')
from smcode import *
msgs = load_messages(sys.argv[1])
val = json.load(open(sys.argv[2]))
c = collections.Counter(w for m in msgs for f in m['fields'] for w in f)
vocab = sorted(c)
print('vocab', len(vocab))
keys = {
 'ascii': lambda w: w,
 'lower': lambda w: (w.lower(), w),
 'lower_rev': lambda w: (w.lower(), w.swapcase()),
 'len_lower': lambda w: (len(w), w.lower(), w),
 'reversed': lambda w: w[::-1].lower(),
}
for name, k in keys.items():
    srt = sorted(vocab, key=k)
    rank = {w: i for i, w in enumerate(srt)}
    pairs = sorted((v, rank[w], w) for w, v in val.items())
    print(name, [(v, r) for v, r, w in pairs][:30])
