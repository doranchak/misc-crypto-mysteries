import json, sys, datetime
files = sys.argv[1:]
seen = {}
for f in files:
    for c in json.load(open(f))['data']:
        seen[c['id']] = c
cs = list(seen.values())
print('total', len(cs))
children = {}
for c in cs:
    children.setdefault(c['parent_id'], []).append(c)
def show(pid, depth):
    for c in sorted(children.get(pid, []), key=lambda c: c['created_utc']):
        t = datetime.datetime.utcfromtimestamp(c['created_utc']).strftime('%Y-%m-%d %H:%M')
        body = c['body'].replace('\n', '\n' + '    '*depth + '  | ')
        print('    '*depth + f"[{c['id']}] u/{c['author']} {t} score={c.get('score')}")
        print('    '*depth + '  | ' + body)
        show('t1_' + c['id'], depth+1)
link = cs[0]['link_id']
show(link, 0)
# orphans
ids = {'t1_'+c['id'] for c in cs} | {link}
orph = [c for c in cs if c['parent_id'] not in ids]
print('orphans', [(c['id'], c['parent_id']) for c in orph])
