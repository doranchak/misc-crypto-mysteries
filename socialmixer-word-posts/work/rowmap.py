import json, sys
main = json.load(open('results/main_table_words.json'))
val = json.load(open(sys.argv[1]))
val = {w: v for w, v in val.items() if w in set(main)}
keys = {'lower,w': lambda w: (w.lower(), w), 'lower,swap': lambda w: (w.lower(), w.swapcase()),
        'ascii': lambda w: w, 'lower,len': lambda w: (w.lower(), -len(w))}
for kn, k in keys.items():
    srt = sorted(main, key=k); r = {w: i for i, w in enumerate(srt)}
    print('==', kn)
    for w, v in sorted(val.items(), key=lambda kv: kv[1]):
        d = (r[w] - v) % 4096
        print(f'{w:5s} v={v:4d} r={r[w]:4d} d={d:4d} d/26={d/26:7.2f} rowv={v//26:3d},{v%26:2d} rowr={r[w]//26:3d},{r[w]%26:2d}')
    break
