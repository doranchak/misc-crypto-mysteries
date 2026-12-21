import json, sys, html, os
base = sys.argv[1]
ids = 'q9z3ij qey5qw rtigu6 sausat sfnyyn sl5a14 ubkhos vgiata w6qu7j xbfwsh ymogf6 z5dahx'.split()
os.makedirs(base + '/../../results/posts', exist_ok=True)
for i, id in enumerate(ids, 1):
    d = json.load(open(f'{base}/sub_{id}.json'))['data'][0]
    s = html.unescape(d['selftext'])
    open(f'{base}/../../results/posts/ch{i:02d}_{id}.txt', 'w').write(s)
    print(i, id, len(s))
