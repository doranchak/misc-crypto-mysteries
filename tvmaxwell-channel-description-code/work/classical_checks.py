"""Negative checks: (1) Caesar/ROT-n and Atbash of each letter group,
(2) are the groups initials of the channel's own video titles (shelf order,
upload list, or the planned-sketch lists Max posted in June/Aug 2019)?
Each check is run on planted controls first.  Run from work/.
Writes ../results/classical_checks.txt (counts and hits only).
"""
import gzip, json, os, random, re
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
R = lambda *p: os.path.join(HERE, '..', *p)
random.seed(8)
A = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ'
GROUPS = ['CLFC', 'AACA', 'PGOW', 'CAWD', 'CCAWD', 'MMH']
out = []
P = out.append

# ---------- (1) shift ciphers against a vocabulary (public-domain book + 10k common words)
book = gzip.open(R('src', 'pg1661.txt.gz'), 'rt', encoding='utf-8').read()
wc = Counter(w.upper() for w in re.findall(r"[A-Za-z]+", book))
vocab = {w for w, k in wc.items() if k >= 2 and len(w) >= 3}
# plus the public google-10000-english list (first20hours/google-10000-english, no-swears version)
vocab |= {w.strip().upper() for w in open(R('src', 'google-10000-english-no-swears.txt')) if len(w.strip()) >= 3}


def variants(g):
    for k in range(26):
        yield 'ROT%d' % k, ''.join(A[(A.index(ch) + k) % 26] for ch in g)
    yield 'Atbash', ''.join(A[25 - A.index(ch)] for ch in g)


P('(1) Shift/Atbash check, vocabulary = %d words (len>=3): Sherlock Holmes PG1661 (freq>=2) + google-10000-english' % len(vocab))
# control: plant real words, encipher with random shift, confirm the check recovers them
pool = sorted(w for w in vocab if len(w) == 4)
planted = random.sample(pool, min(100, len(pool)))
rec = 0
for w in planted:
    k = random.randrange(1, 26)
    c = ''.join(A[(A.index(ch) + k) % 26] for ch in w)
    if any(v == w for _, v in variants(c)):
        rec += 1
P('  control: %d/%d planted Caesar-enciphered 4-letter words recovered' % (rec, len(planted)))
rnd_hits = []
for _ in range(2000):
    g = ''.join(random.choice(A) for _ in range(4))
    rnd_hits.append(sum(v in vocab for _, v in variants(g)))
P('  control: random 4-letter strings give on average %.2f vocabulary hits over 27 variants' % (sum(rnd_hits) / len(rnd_hits)))
for g in GROUPS:
    hits = [(n, v) for n, v in variants(g) if v in vocab and n != 'ROT0']
    P('  %-6s -> %d hits %s' % (g, len(hits), hits))
whole = 'CLFCAACAPGOW'
P('  whole %s: ROT13=%s Atbash=%s (no word segmentation found by eye; 12 letters too short for a Vigenere test)'
  % (whole, dict(variants(whole))['ROT13'], dict(variants(whole))['Atbash']))

# ---------- (2) title-initial hypothesis
tl = json.load(open(R('results', 'description_timeline.json')))
lists = {}
for r in tl:
    for sh in r['shelves']:
        if sh['videos']:
            lists['shelf %s @%s' % (sh['shelf'], r['capture'][:8])] = [t for _, t in sh['videos']]
up = json.load(open(R('src', 'youtube_uploads_list_2026-12-14.json')))
lists['all uploads (2026 order)'] = [t for _, t in up]
lists['planned titles, community post 2019-06-01'] = ['Big Fat Star', 'BIGFOOT HUNT: NYC', 'Rapey the Mouse 2',
    'SINATRA: The Lost Tracks', 'Nobody Told You?', 'Sauna Guy', 'Bathroom Break', 'Behind The Scenes Special!',
    'National Addresses']
lists['planned titles, community post 2019-08-14'] = ['Bigfoot Hunt: NYC', 'Girl Squad', 'Toilet Couch w/ Michael Caine',
    'Can-opener', 'SINATRA: The Lost Tracks', 'The Park Ranger', "Checkin' Under Stuff 2", 'Ghost Lawyer at Large',
    'Oh, Brother', 'After you see this, you will be a karate master', 'The Next Level', 'Behind the Scenes Special!',
    "What's Wrong Junior?", 'Goodyetis', 'Shartland', 'Nobody Told You?']


def initials(titles, skip_the):
    s = ''
    for t in titles:
        w = re.findall(r"[A-Za-z0-9']+", t)
        if skip_the and len(w) > 1 and w[0].lower() == 'the':
            w = w[1:]
        s += w[0][0].upper() if w else ''
    return s


def word_initials(titles):
    """every title expanded to its word initials (CC for Couch Coins)"""
    return [''.join(x[0].upper() for x in re.findall(r"[A-Za-z0-9']+", t)) for t in titles]


def search(target, titles):
    hits = []
    for skip in (False, True):
        s = initials(titles, skip)
        if target in s:
            hits.append('consecutive first letters (skip_the=%s)' % skip)
    wi = word_initials(titles)
    if target in wi:
        hits.append('one title = %s' % titles[wi.index(target)])
    if target in ''.join(wi):
        hits.append('run of title word-initials')
    return hits


P('')
P('(2) Title-initial check over %d title lists (%d titles in all)' % (len(lists), sum(len(v) for v in lists.values())))
# control: plant a 4-title run's initials and check it is found
big = lists['all uploads (2026 order)']
ok = 0
for _ in range(200):
    i = random.randrange(len(big) - 4)
    tgt = initials(big[i:i + 4], False)
    ok += bool(search(tgt, big))
P('  control: %d/200 planted 4-title runs found' % ok)
for g in GROUPS:
    found = [(name, h) for name, ts in lists.items() for h in search(g, ts)]
    P('  %-6s -> %s' % (g, found if found else 'no match'))

open(R('results', 'classical_checks.txt'), 'w').write('\n'.join(out) + '\n')
print('\n'.join(out))
