"""archive.org full-text search helper. Usage: python3.11 -I work/fts_query.py '<query>' [hits]"""
import sys, json, subprocess, urllib.parse
q = sys.argv[1]; n = int(sys.argv[2]) if len(sys.argv) > 2 else 10
url = 'https://archive.org/services/search/beta/page_production/?' + urllib.parse.urlencode(
    {'user_query': q, 'service_backend': 'fts', 'hits_per_page': n})
r = subprocess.run(['curl', '-s', '-m', '120', url], capture_output=True, text=True).stdout
d = json.loads(r)
hits = ((d.get('response') or {}).get('body') or {}).get('hits') or {}
hits = hits.get('hits') or []
print('hits', len(hits))
for h in hits:
    f = h['fields']
    for s in (h.get('highlight') or {}).get('text', []):
        print(f.get('identifier'), '|', (f.get('title') or '')[:50], '|', s.replace('\n', ' ')[:600])
