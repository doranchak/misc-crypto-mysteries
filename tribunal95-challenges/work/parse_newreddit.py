"""Extract comments from archived new-Reddit HTML (window.___r JSON state)."""
import sys, json, re, html, datetime
def load_state(path):
    s = open(path, encoding='utf-8', errors='replace').read()
    i = s.find('window.___r = ')
    if i < 0: return None
    j = s.find('</script>', i)
    js = s[i+len('window.___r = '):j].strip().rstrip(';')
    return json.loads(js)
def rt_to_text(doc):
    out = []
    def walk(n):
        if isinstance(n, dict):
            if 't' in n and isinstance(n['t'], str): out.append(n['t'])
            for k in ('c',):
                if k in n: walk(n[k])
            if n.get('e') in ('par', 'h', 'code'): out.append('\n')
            if n.get('e') == 'spoilertext': pass
        elif isinstance(n, list):
            for x in n: walk(x)
    walk(doc.get('document', doc))
    return ''.join(out)
def spoil_walk(n, inspoiler=False, out=None):
    if out is None: out = []
    if isinstance(n, dict):
        sp = inspoiler or n.get('e') == 'spoilertext'
        if 't' in n and isinstance(n['t'], str):
            out.append(('>!' + n['t'] + '!<') if sp and n.get('e') != 'spoilertext' else n['t'])
        if 'c' in n: spoil_walk(n['c'], sp, out)
        if n.get('e') in ('par', 'h', 'code', 'li'): out.append('\n')
    elif isinstance(n, list):
        for x in n: spoil_walk(x, inspoiler, out)
    return out
for path in sys.argv[1:]:
    st = load_state(path)
    if not st: print('NOSTATE', path); continue
    comments = {}
    def find(n):
        if isinstance(n, dict):
            for k, v in n.items():
                if isinstance(k, str) and k.startswith('t1_') and isinstance(v, dict) and 'author' in v and ('media' in v or 'bodyMD' in v):
                    comments[k] = v
                else: find(v)
        elif isinstance(n, list):
            for x in n: find(x)
    find(st)
    print('=====', path, len(comments), 'comments')
    for cid, c in sorted(comments.items(), key=lambda kv: kv[1].get('created', 0)):
        media = c.get('media') or {}
        body = ''
        if media.get('richtextContent'):
            body = ''.join(spoil_walk(media['richtextContent'].get('document', [])))
        elif c.get('bodyMD'): body = c['bodyMD']
        ts = c.get('created')
        when = datetime.datetime.utcfromtimestamp(ts/1000 if ts and ts > 1e11 else (ts or 0)).strftime('%Y-%m-%d %H:%M')
        print('--', cid, 'parent', c.get('parentId'), c.get('author'), when, 'score', c.get('score'))
        print(body.strip())
