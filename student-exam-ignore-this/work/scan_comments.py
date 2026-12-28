"""Merge the PullPush pages of the r/whatisit thread and list comments of interest."""
import json, glob, sys, datetime, re
cs = {}
for f in sorted(glob.glob('src/pullpush_comments_1lp0esy_p*.json')):
    try: d = json.load(open(f))['data']
    except Exception: continue
    for c in d: cs[c['id']] = c
print('comments', len(cs), file=sys.stderr)
pat = re.compile(sys.argv[1], re.I) if len(sys.argv) > 1 else None
ids = set(sys.argv[2].split(',')) if len(sys.argv) > 2 else set()
for c in sorted(cs.values(), key=lambda c: c['created_utc']):
    if c['author'] == 'poppycocktbbt' or c['id'] in ids or (pat and pat.search(c['body'])):
        print(datetime.datetime.utcfromtimestamp(c['created_utc']).strftime('%m-%d %H:%M'), c['author'], c['id'], c['parent_id'], c['score'], '|', c['body'].replace('\n', ' / ')[:260])
