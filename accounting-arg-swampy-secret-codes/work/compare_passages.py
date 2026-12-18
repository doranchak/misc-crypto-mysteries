"""Usage: python3 -I compare_passages.py arizona.json temple2016.json temple2018.json out.json
For every passage of the Arizona story, check whether The Temple of No (2016 / 2018 builds) has a passage
with the same name, and whether created-timestamp (C), map position (P) and text (T) are identical."""
import json, sys
az, t16, t18 = (json.load(open(p)) for p in sys.argv[1:4])
idx = lambda d: {p['name']: p for p in d['passages']}
A, T16, T18 = idx(az), idx(t16), idx(t18)
rows = []
for p in az['passages']:
    r = dict(name=p['name'], created=p['created'], position=p['position'], chars=len(p['text']))
    for lab, T in (('temple2016', T16), ('temple2018', T18)):
        q = T.get(p['name'])
        r[lab] = None if q is None else dict(same_created=q['created'] == p['created'],
                                             same_position=q['position'] == p['position'],
                                             same_text=q['text'] == p['text'])
    rows.append(r)
json.dump(dict(arizona_build=[az['made_in'], az['built_on']], temple2016_build=[t16['made_in'], t16['built_on']],
               temple2018_build=[t18['made_in'], t18['built_on']], rows=rows), open(sys.argv[4], 'w'), indent=1, ensure_ascii=False)
f = lambda x: '-' if x is None else ''.join(k if x[v] else k.lower() for k, v in (('C', 'same_created'), ('P', 'same_position'), ('T', 'same_text')))
for r in sorted(rows, key=lambda r: r['created']):
    print(f"{r['created']}  {r['position']:>10}  2016:{f(r['temple2016']):3}  2018:{f(r['temple2018']):3}  {r['name'][:60]}")
old = [r for r in rows if r['created'] < '2017']
print(len(rows), 'passages;', len(old), 'carry pre-2017 timestamps;',
      sum(1 for r in old if r['temple2016'] and all(r['temple2016'].values())), 'identical to Temple of No 2016 in created+position+text')
