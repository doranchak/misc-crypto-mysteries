"""Training text for the in-page blind decoder: all of Toldi (prologue + 12 cantos, Wikisource) -> train.txt"""
import re, os
HERE = os.path.dirname(os.path.abspath(__file__))
def clean(raw):
    body = raw[raw.index('<poem>') + 6: raw.index('</poem>')]
    body = re.sub(r'<ref>.*?</ref>', '', body, flags=re.S).replace("'''", '')
    body = re.sub(r'^:+', '', body, flags=re.M); body = re.sub(r'^ +', '', body, flags=re.M)
    return body.strip('\n')
parts = [clean(open(os.path.join(HERE, '..', 'sources', 'toldi_00_elohang.wiki'), encoding='utf-8').read())]
parts += [clean(open(os.path.join(HERE, '..', 'sources', 'toldi_%02d.wiki' % i), encoding='utf-8').read()) for i in range(1, 13)]
open(os.path.join(HERE, 'train.txt'), 'w', encoding='utf-8').write('\n\n'.join(parts))
