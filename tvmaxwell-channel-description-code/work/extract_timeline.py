"""Extract the channel description, channel title and home-page shelves from every
saved Wayback capture of the Max Forrest / TVMaxwell channel page.

Run from this work/ folder:  python3 extract_timeline.py
Writes ../results/description_timeline.json and prints a short table.
"""
import glob, gzip, html, json, os, re

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, '..', 'src', 'wayback')
OUT = os.path.join(HERE, '..', 'results', 'description_timeline.json')


def meta(s, name):
    m = re.search(r'<meta (?:name|property)="%s" content="([^"]*)"' % re.escape(name), s)
    return html.unescape(m.group(1)) if m else None


def json_description(s):
    # polymer-era pages (2020+) carry the full text in channelMetadataRenderer
    m = re.search(r'"channelMetadataRenderer":\{"title":"(?:[^"\\]|\\.)*","description":"((?:[^"\\]|\\.)*)"', s)
    return json.loads('"' + m.group(1) + '"') if m else None


def shelves(s):
    heads = list(re.finditer(r'<h2 class="branded-page-module-title">(.*?)</h2>', s, re.S))
    res = []
    for k, m in enumerate(heads):
        t = re.search(r'branded-page-module-title-text">\s*<span[^>]*>([^<]*)</span>', m.group(1))
        end = heads[k + 1].start() if k + 1 < len(heads) else len(s)
        vids = re.findall(r'href="/watch\?v=([A-Za-z0-9_-]{11})" rel="nofollow">([^<]*)</a>', s[m.end():end])
        res.append({'shelf': html.unescape(t.group(1).strip()) if t else None,
                    'videos': [[v, html.unescape(x).replace(' - Max Forrest', '')] for v, x in vids]})
    return res


rows = []
for f in sorted(glob.glob(os.path.join(SRC, '*.html.gz'))):
    s = gzip.open(f, 'rt', encoding='utf-8', errors='replace').read()
    base = os.path.basename(f).replace('.html.gz', '')
    ts = base.split('_')[1]
    url = ('https://www.youtube.com/user/TVMaxwell' if base.startswith('ch_')
           else 'https://www.youtube.com/channel/UCpCJYMmGNdnrW-8EFXkS6jg')
    rows.append({
        'capture': ts,
        'wayback': 'https://web.archive.org/web/%s/%s' % (ts, url),
        'title': meta(s, 'title'),
        'meta_description': meta(s, 'description'),
        'json_description': json_description(s),
        'keywords': meta(s, 'keywords'),
        'shelves': shelves(s),
    })
rows.sort(key=lambda r: r['capture'])
os.makedirs(os.path.dirname(OUT), exist_ok=True)
json.dump(rows, open(OUT, 'w'), indent=1, ensure_ascii=False)
for r in rows:
    d = r['json_description'] or r['meta_description']
    print(r['capture'], '|', r['title'], '|', repr(d)[:110], '|', [x['shelf'] for x in r['shelves']])
