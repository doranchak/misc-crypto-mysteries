"""Is CLFC-AACA-PGOW(8) / C-A-WD / mmh an acronym (initial letters of words),
enciphered/transposed English text, or a random key?  Plus: does it line up with
the hype-word description it replaced?

Reference text = The Adventures of Sherlock Holmes (Project Gutenberg #1661,
public domain), split in half: first half trains the letter models, second half
supplies the planted controls.  Run from work/:  python3 acronym_stats.py
Writes ../results/acronym_stats.txt (scores/counts only).
"""
import gzip, json, math, os, random, re
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, '..', 'src', 'pg1661.txt.gz')
OUT = os.path.join(HERE, '..', 'results', 'acronym_stats.txt')
random.seed(20190530)
A = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ'

CODE_GROUPS = ['CLFC', 'AACA', 'PGOW', 'CAWD', 'MMH']      # digits ("8") left out
CODE = ''.join(CODE_GROUPS)                                # 19 letters
CODE12 = 'CLFCAACAPGOW'
OLD_DESC = 'comedy funny laugh hard crying love it original wow fav amaze acty the greatest on wwweb'
OLD_INIT = ''.join(w[0] for w in OLD_DESC.upper().split())  # CFLHCLIOWFAATGOW

STOP = set('''a an the and or but if of to in on at by for with from as is are was were be been being it its
this that these those i you he she we they me him her us them my your his our their not no so do does did
have has had will would can could should just than then there here what which who whom when where why how
all any some im dont thats its ive youre hes shes theyre wasnt isnt doesnt didnt cant wont u'''.split())

raw = gzip.open(SRC, 'rt', encoding='utf-8').read()
raw = raw[raw.index('*** START'):raw.index('*** END')]
raw = raw[raw.index('\n') + 1:]
texts = [t for t in re.split(r'\n\s*\n', raw) if t.strip()]
half = len(texts) // 2
train, test = texts[:half], texts[half:]


def words(ts):
    out = []
    for t in ts:
        out += [re.sub(r'[^A-Z]', '', w.upper()) for w in re.findall(r"[A-Za-z']+", t)]
    return [w for w in out if w]


def content(ws):
    return [w for w in ws if w.lower() not in STOP]


def dist(cnt):
    tot = sum(cnt.values())
    return {ch: (cnt.get(ch, 0) + 0.5) / (tot + 13) for ch in A}


tr_words = words(train)
p_text = dist(Counter(''.join(tr_words)))
p_init = dist(Counter(w[0] for w in content(tr_words)))
p_uni = {ch: 1 / 26 for ch in A}
MODELS = {'acronym': p_init, 'text': p_text, 'uniform': p_uni}


def ll(s, p):
    return sum(math.log(p[ch]) for ch in s)


def scores(s):
    return {k: ll(s, p) for k, p in MODELS.items()}


te_words = words(test)
te_content = content(te_words)
te_letters = ''.join(te_words)
n = len(CODE)


def ctrl(kind):
    if kind == 'acronym':
        i = random.randrange(len(te_content) - n)
        return ''.join(w[0] for w in te_content[i:i + n])
    if kind == 'text':
        i = random.randrange(len(te_letters) - n)
        return te_letters[i:i + n]
    return ''.join(random.choice(A) for _ in range(n))


out = []
P = out.append
P('Reference: Sherlock Holmes (PG 1661), %d paragraphs (train %d / control %d), %d train words, %d control content words'
  % (len(texts), len(train), len(test), len(tr_words), len(te_content)))
P('Top word-initial letters (content words): ' + ' '.join('%s%.3f' % (c, p_init[c]) for c in sorted(A, key=lambda c: -p_init[c])[:8]))
P('Top running-text letters:                 ' + ' '.join('%s%.3f' % (c, p_text[c]) for c in sorted(A, key=lambda c: -p_text[c])[:8]))
P('')
sc = scores(CODE)
P('CODE letters %s (n=%d)' % (CODE, n))
P('  log-lik: ' + '  '.join('%s %.2f' % (k, v) for k, v in sc.items()))
P('  LLR acronym-vs-text = %.2f nats, acronym-vs-uniform = %.2f nats'
  % (sc['acronym'] - sc['text'], sc['acronym'] - sc['uniform']))

# planted controls: same length, classify by max log-likelihood
N = 3000
P('')
P('Planted controls (N=%d per class, length %d), classified by max log-likelihood:' % (N, n))
llr_dist = {}
for kind in ['acronym', 'text', 'uniform']:
    cm = Counter()
    llrs = []
    for _ in range(N):
        s = ctrl(kind)
        v = scores(s)
        cm[max(v, key=v.get)] += 1
        llrs.append(v['acronym'] - v['text'])
    llr_dist[kind] = sorted(llrs)
    P('  true %-8s -> ' % kind + '  '.join('%s %4.1f%%' % (k, 100 * cm[k] / N) for k in ['acronym', 'text', 'uniform']))
code_llr = sc['acronym'] - sc['text']
for kind, d in llr_dist.items():
    pct = 100 * sum(1 for x in d if x <= code_llr) / len(d)
    P('  code LLR(acronym-text)=%.2f sits at the %.1f percentile of %s controls (median %.2f)'
      % (code_llr, pct, kind, d[len(d) // 2]))


# alignment with the description it replaced
def lcs(a, b):
    m = [[0] * (len(b) + 1) for _ in range(len(a) + 1)]
    for i in range(len(a)):
        for j in range(len(b)):
            m[i + 1][j + 1] = m[i][j] + 1 if a[i] == b[j] else max(m[i][j + 1], m[i + 1][j])
    return m[-1][-1]


obs = lcs(CODE12, OLD_INIT)
P('')
P('May-2019 description initials: %s (%d words)' % (OLD_INIT, len(OLD_INIT)))
P('LCS(CLFCAACAPGOW, old initials) = %d of 12' % obs)
for kind in ['acronym', 'text', 'uniform']:
    hits, NN = 0, 20000
    for _ in range(NN):
        s = ctrl(kind)[:12]
        if lcs(s, OLD_INIT) >= obs:
            hits += 1
    P('  P(LCS >= %d) for random 12-letter %s strings = %.4f  (%d/%d)' % (obs, kind, hits / NN, hits, NN))

def lcs_swap(a, b):
    """best LCS when one adjacent pair of a may be swapped (the code's CLFC vs the tagline's C F L ... C)"""
    best = lcs(a, b)
    for i in range(len(a) - 1):
        best = max(best, lcs(a[:i] + a[i + 1] + a[i] + a[i + 2:], b))
    return best


obs2 = lcs_swap(CODE12, OLD_INIT)
P('LCS allowing one adjacent swap = %d of 12' % obs2)
for kind in ['acronym', 'uniform']:
    hits, NN = 0, 20000
    for _ in range(NN):
        s = ctrl(kind)[:12]
        if lcs_swap(s, OLD_INIT) >= obs2:
            hits += 1
    P('  P(swap-LCS >= %d) for random 12-letter %s strings = %.4f  (%d/%d)' % (obs2, kind, hits / NN, hits, NN))
# also: the specific landmarks
P('  landmarks: code ends ...GOW  <-> description ends "the Greatest (On Wwweb)"; '
  'code AA <-> "Amaze Acty"; code starts C,L,F,C <-> "Comedy Funny Laugh ... Crying"')

os.makedirs(os.path.dirname(OUT), exist_ok=True)
open(OUT, 'w').write('\n'.join(out) + '\n')
print('\n'.join(out))
