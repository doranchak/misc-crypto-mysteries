import json, sys, datetime, html
for f in sys.argv[1:]:
    try: d = json.load(open(f))['data']
    except Exception as e: print(f, 'ERR', e); continue
    print('=====', f, len(d))
    for c in sorted(d, key=lambda c: c['created_utc']):
        print('--', c['id'], 'parent', c.get('parent_id'), c['author'], datetime.datetime.utcfromtimestamp(int(c['created_utc'])).strftime('%Y-%m-%d %H:%M'), 'score', c.get('score'))
        print(html.unescape(c['body']))
