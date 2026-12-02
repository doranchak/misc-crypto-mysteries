"""Byte 5-gram counts from Hungarian Wikipedia extracts (sources/huwiki_extracts.jsonl.gz) for beam.py."""
import json, math, collections, pickle, sys, re, gzip, os
HERE = os.path.dirname(os.path.abspath(__file__))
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
    return t.replace('\n', '\r\n').encode('utf-8')
N = 5
def build():
    b = corpus()
    cnt = [collections.Counter() for _ in range(N + 1)]
    for n in range(1, N + 1):
        for i in range(len(b) - n + 1):
            cnt[n][b[i:i + n]] += 1
    pickle.dump(cnt, open(os.path.join(HERE, 'lm5.pkl'), 'wb'))
    print(len(b))
if __name__ == '__main__':
    build()
