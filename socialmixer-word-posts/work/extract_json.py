# Collect every r/SocialMixer post found in archived listing/top JSON files -> results/messages.json
import json, glob, os, sys
msgs = {}
for fn in sorted(glob.glob(sys.argv[1] + '/json_*.json')):
    try: d = json.load(open(fn))
    except Exception as e: print('bad', fn, e); continue
    stack = [d]
    while stack:
        x = stack.pop()
        if isinstance(x, dict):
            if x.get('kind') == 't3' and isinstance(x.get('data'), dict):
                p = x['data']
                if p.get('subreddit', '').lower() == 'socialmixer':
                    msgs.setdefault(p['id'], {k: p.get(k) for k in ['id', 'author', 'created_utc', 'title', 'selftext', 'edited', 'num_comments', 'permalink']} | {'source': os.path.basename(fn)})
            # new-reddit gateway json: posts dict keyed by t3_id
            stack.extend(x.values())
        elif isinstance(x, list): stack.extend(x)
print(len(msgs), 'posts from json')
json.dump(msgs, open(sys.argv[2], 'w'), indent=0)
