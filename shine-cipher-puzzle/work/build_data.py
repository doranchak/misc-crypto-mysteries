# Compact data for the report page (results/report_data.json); geometry is recomputed in JS.
import sys, json
from collections import Counter
D = json.load(open(sys.argv[1])); T = json.load(open(sys.argv[2]))
G = D['grid']
row = [''.join(map(str, g)) for g in D['row']]
cnt = Counter(D['plaintext'])
out = dict(
    grid=dict(x0=round(G['x0'], 3), y0=round(G['y0'], 3), s=round(G['s'], 4), h=round(G['h'], 4)),
    offset=D['offset'], L=D['L'], shift=D['shift'], start=D['start'],
    plaintext=D['plaintext'], transcript=D['transcript'], row=row,
    key=D['key'], symbol=D['symbol_of'], counts=dict(cnt),
    plates=[[a, b, up, c] for a, b, up, c, _ in D['plates']],
    inst=[[it['A'], it['B'], it['up'], it['slot'], int(it['full'])] for it in D['instances']],
    thread=dict(post=T['post'], comments=[dict(id=c['id'], parent=c['parent'], author=c['author'], created=c['created'], text=c['text'], links=c['links'], depth=c['depth']) for c in T['comments']]),
)
json.dump(out, open(sys.argv[3], 'w'), separators=(',', ':'))
print(len(json.dumps(out)))
