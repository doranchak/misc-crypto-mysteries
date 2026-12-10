"""Hungarian byte n-gram LM (UTF-8, CRLF) from huwiki extracts + Toldi (wikisource) for the beam decoder."""
import json, collections, pickle, re, gzip, os, glob
HERE = os.path.dirname(os.path.abspath(__file__))
N = 6
def corpus():
    txt = []
    for line in gzip.open(os.path.join(HERE, '..', 'sources', 'huwiki_extracts.jsonl.gz'), 'rt', encoding='utf-8'):
        line = line.strip()
        if not line: continue
        try: d = json.loads(line)
        except Exception: continue
        for p in d['query']['pages'].values():
            txt.append(p.get('extract', ''))
    t = '\n'.join(txt)
    t = re.sub(r'=+ [^=\n]* =+', '', t)
    t = re.sub(r'\n{2,}', '\n\n', t)
    poems = []
    for f in sorted(glob.glob(os.path.join(HERE, '..', 'sources', '*.wiki'))):
        w = open(f, encoding='utf-8').read()
        if '<poem>' not in w: continue
        body = w[w.index('<poem>') + 6: w.index('</poem>')]
        body = re.sub(r'<ref>.*?</ref>', '', body, flags=re.S).replace("'''", '').replace("''", '')
        body = re.sub(r'^[: ]+', '', body, flags=re.M)
        poems.append(body)
    t = t + '\n\n' + '\n\n'.join(poems) * 3
    return t.replace('\n', '\r\n').encode('utf-8')
def build():
    b = corpus()
    cnt = [collections.Counter() for _ in range(N + 1)]
    for n in range(1, N + 1):
        for i in range(len(b) - n + 1):
            cnt[n][b[i:i + n]] += 1
    pickle.dump(cnt, open(os.path.join(HERE, 'lm.pkl'), 'wb'))
    print(len(b))
if __name__ == '__main__':
    build()
