import sys,json
B64='ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/'
tag=sys.argv[1]
rows=json.load(open(f'results/grid_{tag}.json'))
for y,xs,s,layers in rows:
    print(y, ''.join(B64[int(b,2)] if '?' not in b else '.' for b in s), ' x0=',xs[0])
