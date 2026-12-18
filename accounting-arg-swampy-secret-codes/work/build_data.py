"""Usage: python3 -I build_data.py <report folder>
Writes the compact data blob embedded in index.html (between the DATA markers)."""
import json, sys, re, os
F = sys.argv[1]
def pas(fn, keep_text=()):
    d = json.load(open(os.path.join(F, 'src', fn)))
    out = []
    for p in d['passages']:
        if 'Twine.image' in p['tags']: continue
        x, y = map(int, p['position'].split(','))
        out.append(dict(i=p['index'], n=p['name'], c=p['created'], x=x, y=y, t=p['tags'],
                        l=p.get('links') or [m.split('|')[-1] for m in re.findall(r'\[\[([^\]]*)\]\]', p['text'])],
                        **({'text': p['text']} if p['name'] in keep_text else {})))
    return dict(build=[d['made_in'], d['built_on']], passages=out)
cmp = {r['name']: r for r in json.load(open(os.path.join(F, 'results', 'passage-comparison.json')))['rows']}
flag = lambda x: None if x is None else ''.join(k if x[v] else k.lower() for k, v in (('C', 'same_created'), ('P', 'same_position'), ('T', 'same_text')))
data = dict(arizona=pas('arizona-passages.json', keep_text=('secret', 'StoryAuthor', 'StoryTitle')),
            temple2016=pas('temple-of-no-2016-passages.json', keep_text=('secret',)),
            codes=['jtp7bnHy', 'up6hYjkT', 'DCaq4sUE', '9XyAWFB2', 'tYXeDAeD'],
            argcodes=['72O9N0YW', '85GR4DQ7', 'JJ69IMD2', 'B928AA6D'],
            hash='#.0.8e.q.3.2.c.7.4.n.g.j.l.1.k.i.b')
for p in data['arizona']['passages']:
    r = cmp[p['n']]; p['f16'] = flag(r['temple2016']); p['f18'] = flag(r['temple2018'])
blob = json.dumps(data, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/')
p = os.path.join(F, 'index.html')
s = open(p, encoding='utf-8').read()
s = re.sub(r'(<script id="data" type="application/json">).*?(</script>)', lambda m: m.group(1) + blob + m.group(2), s, flags=re.S)
open(p, 'w', encoding='utf-8').write(s)
print('data bytes', len(blob))
