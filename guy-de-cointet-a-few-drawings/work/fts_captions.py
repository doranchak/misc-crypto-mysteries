"""Look up each plain-English caption in the archive.org full-text search (books).
Usage: python3.11 -I work/fts_captions.py -> results/fts_captions.json
"""
import json, subprocess, urllib.parse, time
Q = {
 '01a': '"with pleasure the waitress repeats"',
 '01b': '"How wise she is"',
 '02': '"I wonder where I have seen a photograph like that before"',
 '03a': '"What an incident"',
 '05': '"It\'s enough to make you weep"',
 '07': '"Meanwhile little Sophie"',
 '08': '"It was sometime last summer"',
 '10': '"the sun broke from behind clouds" "granite staircase"',
 '11': '"From then on, how clear everything becomes"',
 '12a': '"I say it\'s finished, and so it is"',
 '12b': '"plenty long enough as is"',
 '15': '"said the handsome young man with tears in his eyes"',
 '16': '"In a frenzy of curiosity the happy mother"',
 '17': '"And behind the bedroom door"',
 '18': '"After which a love for solitude developed in him"',
 '19': '"There is not much else to tell you that can be conveniently written"',
 '20': '"the cat jumped to the ground and slipped away"',
 '21': '"I can no longer find my way, I wander about utterly confused"',
}
out = {}
for k, q in Q.items():
    url = 'https://archive.org/services/search/beta/page_production/?' + urllib.parse.urlencode(
        {'user_query': q, 'service_backend': 'fts', 'hits_per_page': 10})
    try:
        r = subprocess.run(['curl', '-s', '-m', '90', url], capture_output=True, text=True).stdout
        d = json.loads(r)
        hits = d.get('response', {}).get('body', {}).get('hits', {}).get('hits', [])
        out[k] = [{'id': h['fields'].get('identifier'), 'title': h['fields'].get('title'),
                   'date': h['fields'].get('date'), 'snip': (h.get('highlight') or {}).get('text', [])[:2]} for h in hits]
    except Exception as e:
        out[k] = {'error': str(e), 'raw': r[:300] if 'r' in dir() else ''}
    print(k, len(out[k]) if isinstance(out[k], list) else out[k], flush=True)
    json.dump(out, open('results/fts_captions.json', 'w'), indent=1)
    time.sleep(2)
