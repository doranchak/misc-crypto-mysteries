#!/usr/bin/env python3
"""Pull the useful JSON out of the archived (Wayback Machine) Reddit pages in src/wayback/.

    python3 -I work/extract_wayback.py   ->  results/wayback_extract.json + printed summary

The 2022 new-Reddit pages embed their Redux state as JSON; we cut out
 - the deleted comment hy6prwv in the szxzyr thread (author + body),
 - the deleted comment hyaqrdi in Im_Zayk's t02m2i thread,
 - the deleted comment hy87wq9 in the t05l9d ("Vegenère") thread,
 - the "about" record and the rules widget of r/cipherbutprivate and r/DecryptCipher.
"""
import gzip
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
WB = os.path.join(ROOT, 'src', 'wayback')

CAPTURES = {
    'szxzyr_hy6prwv': 'https://web.archive.org/web/20220224023033/https://www.reddit.com/r/Cipher/comments/szxzyr/comment/hy6prwv/',
    'szxzyr_post': 'https://web.archive.org/web/20220224012834/https://www.reddit.com/r/Cipher/comments/szxzyr/this_is_the_link/',
    'lounge_hy7236d': 'https://web.archive.org/web/20220224040628/https://www.reddit.com/r/cipherbutprivate/comments/szxv5j/comment/hy7236d/',
    'dc_lounge': 'https://web.archive.org/web/20220224072736/https://www.reddit.com/r/DecryptCipher/comments/t04zl9/rdecryptcipher_lounge/',
    't02m2i_hyaqrdi': 'https://web.archive.org/web/20220224215151/https://www.reddit.com/r/Cipher/comments/t02m2i/comment/hyaqrdi/',
    't05l9d_hy87wq9': 'https://web.archive.org/web/20220224112002/https://www.reddit.com/r/Cipher/comments/t05l9d/comment/hy87wq9/',
}


def load(name):
    return gzip.open(os.path.join(WB, name + '.html.gz'), 'rt', encoding='utf-8', errors='replace').read()


def cut(s, start, open_ch, close_ch):
    """Return the balanced JSON value that starts at s[start] (open_ch)."""
    d = 0
    for k in range(start, len(s)):
        if s[k] == open_ch:
            d += 1
        elif s[k] == close_ch:
            d -= 1
            if d == 0:
                return json.loads(s[start:k + 1])
    raise ValueError('unbalanced')


def comment(s, cid):
    m = re.search(r'"t1_%s":\{"author"' % cid, s)
    if not m:
        return None
    o = cut(s, m.start() + len('"t1_%s":' % cid), '{', '}')
    doc = o.get('media', {}).get('richtextContent', {}).get('document', [])
    text = []
    for par in doc:
        text.append(''.join(('r/' if c.get('e') == 'r/' else '') + c.get('t', '') for c in par.get('c', [])))
    return {'id': cid, 'author': o['author'], 'created_utc': o['created'], 'isDeleted': o['isDeleted'],
            'text': '\n'.join(text), 'richtext': doc}


def about(s):
    m = re.search(r'"subreddits":\{"about":\{"(t5_[a-z0-9]+)":', s)
    if not m:
        return None
    o = cut(s, m.end(), '{', '}')
    keep = ('subscribers', 'created', 'publicDescription', 'restrictPosting', 'restrictCommenting')
    r = {k: o.get(k) for k in keep}
    r['id'] = m.group(1)
    m2 = re.search(r'"models":\{"%s":\{"displayText"' % m.group(1), s)
    if m2:
        mod = cut(s, m2.start() + len('"models":{"%s":' % m.group(1)), '{', '}')
        r.update({'name': mod.get('name'), 'title': mod.get('title'), 'type': mod.get('type')})
    return r


def rules(s):
    m = re.search(r'"widget_rules-[0-9a-z]+":\{"styles"', s)
    if not m:
        return None
    j = s.find('"data":[', m.start()) + len('"data":')
    return [{'priority': r['priority'], 'createdUtc': r['createdUtc'], 'shortName': r['shortName'],
             'description': r['description']} for r in cut(s, j, '[', ']')]


out = {'captures': CAPTURES}
s = load('szxzyr_hy6prwv')
out['szxzyr_deleted_comment_hy6prwv'] = comment(s, 'hy6prwv')
s = load('t02m2i_hyaqrdi')
out['t02m2i_deleted_comment_hyaqrdi'] = comment(s, 'hyaqrdi')
s = load('t05l9d_hy87wq9')
out['t05l9d_deleted_comment_hy87wq9'] = comment(s, 'hy87wq9')
s = load('lounge_hy7236d')
out['r_cipherbutprivate_about'] = about(s)
out['r_cipherbutprivate_rules'] = rules(s)
out['r_cipherbutprivate_lounge_comment_hy7236d'] = comment(s, 'hy7236d')
s = load('dc_lounge')
out['r_DecryptCipher_about'] = about(s)
out['r_DecryptCipher_rules'] = rules(s)

json.dump(out, open(os.path.join(ROOT, 'results', 'wayback_extract.json'), 'w'), indent=1, ensure_ascii=False)
c = out['szxzyr_deleted_comment_hy6prwv']
print('deleted comment hy6prwv:', c['author'], c['created_utc'], repr(c['text']))
c = out['t05l9d_deleted_comment_hy87wq9']
print('deleted comment hy87wq9:', c['author'], c['created_utc'], repr(c['text']))
c = out['t02m2i_deleted_comment_hyaqrdi']
print('deleted comment hyaqrdi:', c['author'], c['created_utc'], repr(c['text']))
print('r/cipherbutprivate about:', out['r_cipherbutprivate_about'])
for r in out['r_cipherbutprivate_rules'] or []:
    print('   rule', r['priority'], r['createdUtc'], r['shortName'])
print('r/DecryptCipher about:', out['r_DecryptCipher_about'], 'rules:', out['r_DecryptCipher_rules'])
