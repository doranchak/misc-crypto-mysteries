"""Shared helpers for the Chaos Strikes Back 'Grynix' scroll analysis."""
import os, math, random, re, collections
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, 'data')

# Text exactly as stored in the CSB (Atari ST) dungeon, line breaks = '/'
SCROLL_LINES = ['GRYNIX', '', 'ERNUM QUEY KI', 'SKEBOW REDNIM', 'U OS DEY', 'WEFNA ENOCARN', 'AQUANTANA']
CT_WORDS = 'GRYNIX ERNUM QUEY KI SKEBOW REDNIM U OS DEY WEFNA ENOCARN AQUANTANA'.split()
CT = ''.join(CT_WORDS)
LENS = [len(w) for w in CT_WORDS]
A = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ'

def load_corpus():
    t = open(os.path.join(DATA, 'en_corpus.txt')).read().upper()
    t = re.sub(r'[^A-Z ]+', ' ', t)
    return re.sub(r' +', ' ', t).strip()

def load_words(n=60000):
    out = []
    for line in open(os.path.join(DATA, 'words60k.txt')):
        p = line.split()
        if len(p) >= 2 and p[0].isalpha():
            out.append((p[0].upper(), int(p[1])))
        if len(out) >= n: break
    return out

class CharLM:
    """Interpolated character 5-gram model over A-Z + space (Jelinek-Mercer)."""
    LAM = (0.45, 0.25, 0.15, 0.10, 0.05)
    def __init__(self, text=None, cache=os.path.join(HERE, 'cache_lm5.npy')):
        V = 27; self.V = V
        if os.path.exists(cache):
            self.lp = np.load(cache); return
        text = text or load_corpus()
        s = np.array([0 if c == ' ' else ord(c) - 64 for c in text], dtype=np.int64)
        def counts(k):
            ids = np.zeros(len(s) - k + 1, dtype=np.int64)
            for j in range(k): ids = ids * V + s[j:len(s) - k + 1 + j]
            return np.bincount(ids, minlength=V ** k).astype(np.float64).reshape((V,) * k)
        cs = [counts(k) for k in range(1, 6)]
        p1 = (cs[0] + 0.5) / (cs[0].sum() + 0.5 * V)
        def cond(c):
            d = c.sum(axis=-1, keepdims=True)
            return np.where(d > 0, c / np.maximum(d, 1), 1.0 / V)
        p2, p3, p4, p5 = (cond(c) for c in cs[1:])
        l5, l4, l3, l2, l1 = self.LAM
        P = (l5 * p5 + l4 * p4[None] + l3 * p3[None, None] + l2 * p2[None, None, None]
             + l1 * p1[None, None, None, None])
        self.lp = np.log(P).astype(np.float32).ravel()
        np.save(cache, self.lp)
    def ids(self, text):
        return np.array([0 if c == ' ' else ord(c) - 64 for c in text], dtype=np.int64)
    def score(self, text):
        """Total log-prob of ' text ' (word breaks as spaces)."""
        V = self.V
        a = np.concatenate([[0, 0, 0, 0], self.ids(text), [0]])
        k = (((a[:-4] * V + a[1:-3]) * V + a[2:-2]) * V + a[3:-1]) * V + a[4:]
        return float(self.lp[k].sum())
    def per_char(self, text):
        return self.score(text) / (len(text) + 1)

_WORDSET = None
def wordset():
    global _WORDSET
    if _WORDSET is None:
        _WORDSET = {w for w, c in load_words(60000)}
    return _WORDSET

def dict_cover(words, ws=None):
    """Fraction of letters that sit in words found in the 60k list (1-letter: only A/I/O)."""
    ws = ws or wordset()
    good = sum(len(w) for w in words if (w in ws and (len(w) > 1 or w in ('A', 'I', 'O'))))
    return good / max(1, sum(len(w) for w in words))

class Gibberish:
    """Order-3 character Markov model over English word types (frequency weighted):
    produces English-sounding non-words with a chosen length. Used as the null."""
    def __init__(self, n=20000, order=3, seed=1):
        self.order = order; self.rnd = random.Random(seed)
        self.t = collections.defaultdict(collections.Counter)
        web2 = {l.strip().upper() for l in open('/usr/share/dict/web2')}
        for w, c in load_words(n):
            if len(w) <= 3 and w not in web2: continue
            if len(w) == 1 and w not in ('A', 'I', 'O'): continue
            wt = max(1, int(math.log10(c)))
            s = '^' * order + w + '$'
            for i in range(order, len(s)):
                self.t[s[i - order:i]][s[i]] += wt
        self.real = wordset()
    def word(self, L, allow_real=True):
        for _ in range(20000):
            ctx = '^' * self.order; out = ''
            while True:
                c = self.t[ctx]
                ch = self.rnd.choices(list(c), weights=list(c.values()))[0]
                if ch == '$': break
                out += ch; ctx = ctx[1:] + ch
                if len(out) > L: break
            if len(out) == L and (allow_real or L <= 2 or out not in self.real):
                return out
        return ''.join(self.rnd.choice(A) for _ in range(L))
    def text(self, lens=LENS, allow_real=False):
        return [self.word(L, allow_real) for L in lens]

def english_samples(corpus, n, lens=LENS, seed=2, ws=None):
    """Random runs of real English words (from the corpus) with the scroll's word count;
    lengths not forced. Filtered to read like prose (>=2 function words)."""
    rnd = random.Random(seed)
    toks = corpus.split(); FW = {'THE', 'OF', 'AND', 'TO', 'A', 'IN', 'IS', 'IT', 'THAT', 'WAS', 'FOR', 'ON', 'AS', 'WITH', 'BY', 'HE', 'AT', 'BE', 'THIS', 'FROM', 'OR', 'ARE', 'AN', 'HIS', 'WHICH'}
    out = []
    while len(out) < n:
        i = rnd.randrange(len(toks) - 20)
        ws_ = toks[i:i + len(lens)]
        if sum(w in FW for w in ws_) >= 2 and 40 <= sum(map(len, ws_)) <= 72 and all(len(w) > 0 for w in ws_):
            out.append(ws_)
    return out
