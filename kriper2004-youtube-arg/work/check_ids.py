"""Check candidate YouTube video IDs for existence via the public thumbnail URL
(https://i.ytimg.com/vi/<id>/default.jpg -> 200 if the video exists, 404 otherwise).
usage: check_ids.py ids.txt results.tsv   (one ID per line; read-only GET requests, ~4/s)"""
import sys, time, urllib.request, urllib.error
ids = [l.strip() for l in open(sys.argv[1]) if l.strip()]
seen = set()
out = open(sys.argv[2], 'a')
for vid in ids:
    if vid in seen or len(vid) != 11: continue
    seen.add(vid)
    url = f'https://i.ytimg.com/vi/{vid}/default.jpg'
    try:
        req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
        code = urllib.request.urlopen(req, timeout=15).status
    except urllib.error.HTTPError as e:
        code = e.code
    except Exception as e:
        code = 'ERR'
    out.write(f'{vid}\t{code}\n'); out.flush()
    if code != 404: print('HIT/odd', vid, code, flush=True)
    time.sleep(0.25)
print('checked', len(seen))
