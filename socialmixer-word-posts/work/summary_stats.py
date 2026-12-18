"""Summarise every archived r/SocialMixer message: header, field word counts, terminator, payload byte length.
usage: python3 -I work/summary_stats.py results/posts_all.json src/transcription.txt results/summary.json"""
import json, sys, collections, datetime, re
sys.path.insert(0, __file__.rsplit('/', 1)[0])
from smcode import parse_post

NIB = ['Amoy', 'Ayez', 'bit', 'byte', 'clo', 'Daer', 'diga', 'duns', 'Envy', 'Fein', 'Fri', 'giro', 'HALL', 'heid', 'Hsi', 'Ione']
MARK = 'June'

def field_bytes(words):
    """payload length in bytes implied by word count + terminator (None if not integral)"""
    n = len(words)
    if words[-1] == MARK: bits = (n - 1) * 12 - 4      # last regular word holds 8 bits + zero nibble
    elif words[-1] in NIB: bits = (n - 1) * 12 + 4     # final nibble word
    else: bits = n * 12
    return bits // 8 if bits % 8 == 0 else None

def main(posts_path, target_path, out_path):
    posts = json.load(open(posts_path))
    posts = sorted(posts.values(), key=lambda p: p['created_utc'] or 0)
    tgt = open(target_path).read()
    posts.append(dict(id='(target, Vsx3UCH screenshot)', author='?', created_utc=1582814633, title='', selftext=tgt))
    rows, tokens, authors, nodes = [], collections.Counter(), collections.Counter(), collections.Counter()
    for p in posts:
        authors[p['author']] += 1
        for k, m in enumerate(parse_post(p['selftext'])):
            nodes[m['sender']] += 1; nodes[m['recipient']] += 1
            fl = []
            for f in m['fields']:
                if not f: continue
                tokens.update(f)
                fl.append(dict(n=len(f), last=f[-1], bytes=field_bytes(f), first=' '.join(f[:4])))
            rows.append(dict(post=p['id'], author=p['author'], date=datetime.datetime.fromtimestamp(m['ts'], datetime.UTC).strftime('%Y-%m-%d %H:%M'),
                             sender=m['sender'], recipient=m['recipient'], ts=m['ts'], fields=fl))
    fmt = collections.Counter(tuple(f['n'] for f in r['fields']) if len(r['fields']) > 1 else ('1x', r['fields'][0]['n']) for r in rows)
    out = dict(n_posts=len(posts) - 1, n_messages=len(rows), authors=authors.most_common(), nodes=nodes.most_common(),
               distinct_tokens=len(tokens), first=min(r['date'] for r in rows), last=max(r['date'] for r in rows),
               nonintegral=[(r['post'], f['n'], f['last']) for r in rows for f in r['fields'] if f['bytes'] is None],
               single_field_bytes=sorted(collections.Counter(f['bytes'] for r in rows if len(r['fields']) == 1 for f in r['fields']).items()),
               single_field_mod16=sorted(collections.Counter(f['bytes'] % 16 for r in rows if len(r['fields']) == 1 for f in r['fields'] if f['bytes']).items()),
               multi_field_tail_bytes=sorted(collections.Counter(f['bytes'] for r in rows if len(r['fields']) > 1 for f in r['fields'][1:]).items()),
               formats=[(str(k), v) for k, v in fmt.most_common()], rows=rows)
    json.dump(out, open(out_path, 'w'), indent=1)
    for k, v in out.items():
        if k != 'rows': print(k, v if not isinstance(v, list) or len(v) < 40 else v[:40])

if __name__ == '__main__':
    main(*sys.argv[1:4])
