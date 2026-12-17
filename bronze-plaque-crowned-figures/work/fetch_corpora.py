"""Fetch small plain-text corpora for the letter-model tests (kept outside the repo).

- Leipzig Corpora Collection, 30K-sentence Wikipedia samples: Latin, English, Romanian,
  Greek, Bulgarian, Russian (downloads.wortschatz-leipzig.de/corpora/<name>.tar.gz).
- Church Slavonic Wikipedia (cu.wikipedia.org), article extracts via the API.
- SBL Greek New Testament (Koine), from github.com/LogosBible/SBLGNT.
Usage: python3.11 fetch_corpora.py OUT_DIR
"""
import io, json, os, sys, tarfile, time, urllib.request, urllib.parse

out = sys.argv[1]; os.makedirs(out, exist_ok=True)
UA = {'User-Agent': 'cipher-study-script/1.0 (research)'}

def get(url, tries=4):
    for k in range(tries):
        try:
            return urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=120).read()
        except Exception:
            time.sleep(3 + 3 * k)
    return b''

LEIPZIG = {'la': 'lat_wikipedia_2014_30K', 'en': 'eng_wikipedia_2016_30K', 'ro': 'ron_wikipedia_2021_30K',
           'el': 'ell_wikipedia_2021_30K', 'bg': 'bul_wikipedia_2021_30K', 'ru': 'rus_wikipedia_2021_30K'}
for lang, name in LEIPZIG.items():
    dst = os.path.join(out, f'wiki_{lang}.txt')
    if os.path.exists(dst):
        continue
    raw = get(f'https://downloads.wortschatz-leipzig.de/corpora/{name}.tar.gz')
    tf = tarfile.open(fileobj=io.BytesIO(raw), mode='r:gz')
    for m in tf.getmembers():
        if m.name.endswith('-sentences.txt'):
            lines = tf.extractfile(m).read().decode('utf-8', 'replace').splitlines()
            text = '\n'.join(l.split('\t', 1)[-1] for l in lines)
            open(dst, 'w').write(text)
            print(lang, len(text), 'chars')

# Church Slavonic Wikipedia: list pages, then fetch extracts one by one
dst = os.path.join(out, 'wiki_cu.txt')
if not os.path.exists(dst):
    titles, cont = [], {}
    while len(titles) < 400:
        q = dict(action='query', format='json', list='allpages', apnamespace=0, aplimit=200, apfilterredir='nonredirects', **cont)
        j = json.loads(get('https://cu.wikipedia.org/w/api.php?' + urllib.parse.urlencode(q)) or b'{}')
        titles += [p['title'] for p in j.get('query', {}).get('allpages', [])]
        if 'continue' not in j: break
        cont = {'apcontinue': j['continue']['apcontinue']}
    texts = []
    for i in range(0, len(titles), 20):
        q = dict(action='query', format='json', prop='revisions', rvprop='content', rvslots='main',
                 titles='|'.join(titles[i:i + 20]))
        j = json.loads(get('https://cu.wikipedia.org/w/api.php?' + urllib.parse.urlencode(q)) or b'{}')
        for p in j.get('query', {}).get('pages', {}).values():
            for r in p.get('revisions', []):
                texts.append(r['slots']['main'].get('*', ''))
        time.sleep(0.5)
    open(dst, 'w').write('\n'.join(texts))
    print('cu', sum(len(t) for t in texts), 'chars (wikitext; markup letters are Latin and get filtered out)')

books = ['Matt', 'Mark', 'Luke', 'John', 'Acts', 'Rom', '1Cor', '2Cor', 'Gal', 'Eph', 'Heb', 'Rev']
dst = os.path.join(out, 'sblgnt.txt')
if not os.path.exists(dst):
    parts = [get(f'https://raw.githubusercontent.com/LogosBible/SBLGNT/master/data/sblgnt/text/{b}.txt').decode('utf-8', 'replace')
             for b in books]
    open(dst, 'w').write('\n'.join(parts))
    print('sblgnt', sum(len(p) for p in parts), 'chars')
