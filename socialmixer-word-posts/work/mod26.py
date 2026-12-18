import json, sys, collections
main = json.load(open('results/main_table_words.json'))
val = json.load(open(sys.argv[1])); S = set(main)
val = {w: v for w, v in val.items() if w in S}
keys = {
 'lower,w': lambda w: (w.lower(), w),
 'lower,swap': lambda w: (w.lower(), w.swapcase()),
 'lower,upper-first-rev': lambda w: (w.lower(), [ch.islower() for ch in w]),
 'lower,len?': lambda w: (w.lower(), sum(ch.isupper() for ch in w)),
 'lower,-up': lambda w: (w.lower(), -sum(ch.isupper() for ch in w)),
 'ascii': lambda w: w,
}
for kn, k in keys.items():
    srt = sorted(main, key=k); r = {w: i for i, w in enumerate(srt)}
    res = collections.Counter((r[w] - v) % 26 for w, v in val.items())
    print(f'{kn:22s}', res.most_common(5))
