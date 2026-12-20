"""archive.org full-text search helper: python3 -I work/fts.py '<query>' [outfile]"""
import json, subprocess, sys, urllib.parse
q = sys.argv[1]
url = ('https://archive.org/services/search/beta/page_production/?user_query=' +
       urllib.parse.quote(q) + '&service_backend=fts&hits_per_page=50')
raw = subprocess.run(['curl', '-s', '-m', '120', url], capture_output=True, text=True).stdout
if len(sys.argv) > 2:
    open(sys.argv[2], 'w').write(raw)
def walk(o):
    if isinstance(o, dict):
        if isinstance(o.get('hits'), dict) and 'hits' in o['hits']:
            return o['hits']['hits']
        for v in o.values():
            r = walk(v)
            if r is not None: return r
    if isinstance(o, list):
        for v in o:
            r = walk(v)
            if r is not None: return r
try:
    d = json.loads(raw)
except Exception:
    print('ERR', raw[:200]); sys.exit(1)
hits = walk(d) or []
for h in hits:
    f = h['fields']
    print(f.get('identifier'), f.get('page_num'), f.get('filename'), '||', ' ... '.join(h.get('highlight', {}).get('text', [])))
