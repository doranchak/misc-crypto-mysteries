# Download one Wayback snapshot (raw, id_) of every archived r/SocialMixer URL listed in the CDX file.
import json, os, re, subprocess, sys, time
cdx = json.load(open(sys.argv[1]))[1:]
out = sys.argv[2]; os.makedirs(out, exist_ok=True)
seen = {}
for ts, st, url in [(r[1], r[4], r[2]) for r in cdx]:
    if st != '200': continue
    m = re.search(r'/comments/([a-z0-9]+)', url)
    if m: key = 'post_' + m.group(1)
    elif '.json' in url:
        m2 = re.search(r'source_post_id=t3_([a-z0-9]+)', url)
        key = ('json_' + url.split('?')[0].rstrip('/').split('/')[-1].replace('.json', '') + ('_' + m2.group(1) if m2 else '') + ('_after' if 'after=' in url else '') + '_' + ts)
    else: key = 'listing_' + ts
    if key in seen: continue
    seen[key] = (ts, url)
print(len(seen), 'to fetch')
for key, (ts, url) in sorted(seen.items()):
    fn = os.path.join(out, key + ('.json' if key.startswith('json') else '.html'))
    if os.path.exists(fn) and os.path.getsize(fn) > 2000: continue
    w = f'https://web.archive.org/web/{ts}id_/{url}'
    for attempt in range(4):
        r = subprocess.run(['curl', '-s', '-L', '--max-time', '60', '-o', fn, '-w', '%{http_code}', w], capture_output=True, text=True)
        if r.stdout == '200' and os.path.getsize(fn) > 2000: break
        time.sleep(5 * (attempt + 1))
    print(key, r.stdout, os.path.getsize(fn) if os.path.exists(fn) else 0, flush=True)
    time.sleep(1)
