#!/usr/bin/env python3
"""Download the Leipzig Corpora Collection samples used as language references and reduce them to
lowercase a-z text (diacritics stripped), one file per language code: la cy de it hu fi eu tr.

Usage: python3 fetch_leipzig.py <outdir>
The corpora are not redistributed with this report; only derived statistics are published.
"""
import glob
import os
import re
import sys
import tarfile
import unicodedata
import urllib.request

CORPORA = {'la': 'lat_wikipedia_2014_30K', 'cy': 'cym_wikipedia_2016_30K', 'de': 'deu_wikipedia_2021_30K',
           'it': 'ita_wikipedia_2021_30K', 'hu': 'hun_wikipedia_2021_30K', 'fi': 'fin_wikipedia_2021_30K',
           'eu': 'eus_wikipedia_2021_30K', 'tr': 'tur_wikipedia_2021_30K'}


def main():
    out = sys.argv[1]
    os.makedirs(out, exist_ok=True)
    for code, name in CORPORA.items():
        tgz = os.path.join(out, name + '.tar.gz')
        if not os.path.exists(tgz):
            urllib.request.urlretrieve(f'https://downloads.wortschatz-leipzig.de/corpora/{name}.tar.gz', tgz)
        with tarfile.open(tgz) as tf:
            member = [m for m in tf.getmembers() if m.name.endswith('-sentences.txt')][0]
            raw = tf.extractfile(member).read().decode('utf-8', 'ignore')
        t = '\n'.join(l.split('\t', 1)[1] if '\t' in l else l for l in raw.splitlines())
        t = unicodedata.normalize('NFKD', t)
        t = ''.join(c for c in t if not unicodedata.combining(c)).lower()
        t = re.sub(r'[^a-z]+', ' ', t)
        open(os.path.join(out, code + '.txt'), 'w').write(t)
        print(code, len(t.replace(' ', '')), 'letters')


if __name__ == '__main__':
    main()
