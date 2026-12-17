"""Shared pieces for lang_tests.py and word_tests.py: the glyph sequence, candidate letters,
text normalisation, the trigram letter model and the Viterbi best-reading search."""
import json, math, os, random, re, sys, unicodedata
from collections import Counter, defaultdict

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
from glyphs import TYPES  # noqa: E402

random.seed(20261216)

T = json.load(open(os.path.join(ROOT, 'src', 'transcription.json')))
main = [g for g in T['glyphs'] if g['group'] in ('L1', 'L2', 'L3')]
labels = {k: [g for g in T['glyphs'] if g['group'] == k] for k in ('LU', 'LD', 'RU', 'RD')}

# ----------------------------------------------------------------- text normalisation
def strip_acc(s):
    return ''.join(c for c in unicodedata.normalize('NFD', s) if unicodedata.category(c) != 'Mn')

ALPHA = {
    'lat': 'abcdefghijklmnopqrstuvwxyz',
    'grc': 'αβγδεζηθικλμνξοπρστυφχψω',
    'cyr': 'абвгдежзийклмнопрстуфхцчшщъыьэюя',
}
CU_MAP = {'ѧ': 'я', 'ѫ': 'у', 'ѡ': 'о', 'ꙋ': 'у', 'ѻ': 'о', 'ї': 'и', 'і': 'и', 'ѕ': 'з', 'ѯ': 'кс',
          'ѱ': 'пс', 'ѳ': 'ф', 'ѵ': 'и', 'ѣ': 'е', 'ё': 'е', 'ꙗ': 'я', 'ѥ': 'е', 'ѩ': 'я', 'ѭ': 'ю',
          'ꙁ': 'з', 'ꙃ': 'з', 'ѹ': 'у', 'ꙑ': 'ы', 'є': 'е', 'ў': 'у', 'ѿ': 'от', 'ꙍ': 'о', 'ꙩ': 'о',
          'ꙫ': 'о', 'ꙭ': 'о', 'ꚙ': 'о', 'ꙮ': 'о'}

def norm(text, script):
    t = text.lower()
    if script == 'grc':
        t = strip_acc(t).replace('ς', 'σ').replace('ϲ', 'σ')
    elif script == 'cyr':
        t = ''.join(CU_MAP.get(c, c) for c in t)
        t = strip_acc(t)  # removes titlos and accents (combining marks)
        t = t.replace('й', 'и')
    else:
        t = strip_acc(t)
    a = set(ALPHA[script])
    return ''.join(c for c in t if c in a)

# ----------------------------------------------------------------- trigram model
class Tri:
    def __init__(self, text, alpha):
        self.A = alpha; V = len(alpha)
        c3, c2, c1 = Counter(), Counter(), Counter()
        for i in range(len(text)):
            c1[text[i]] += 1
            if i >= 1: c2[text[i-1:i+1]] += 1
            if i >= 2: c3[text[i-2:i+1]] += 1
        self.c3, self.c2, self.c1, self.N = c3, c2, c1, len(text)
        # bigram context counts
        self.ctx2 = Counter(); self.ctx1 = Counter()
        for k, v in c3.items(): self.ctx2[k[:2]] += v
        for k, v in c2.items(): self.ctx1[k[:1]] += v
        self.V = V; self.cache = {}

    def lp(self, h, c):
        key = (h, c)
        if key in self.cache: return self.cache[key]
        p1 = (self.c1[c] + 0.5) / (self.N + 0.5 * self.V)
        if len(h) >= 1:
            d1 = self.ctx1[h[-1]]
            p2 = (self.c2[h[-1] + c] + 1.0 * p1) / (d1 + 1.0) if d1 else p1
        else:
            p2 = p1
        if len(h) >= 2:
            d2 = self.ctx2[h[-2:]]
            p3 = (self.c3[h[-2:] + c] + 1.0 * p2) / (d2 + 1.0) if d2 else p2
        else:
            p3 = p2
        v = math.log(p3); self.cache[key] = v
        return v

    def seq_lp(self, s):
        return sum(self.lp(s[max(0, i-2):i], s[i]) for i in range(len(s)))

def viterbi(model, segs):
    """segs: list of segments; each segment a list of candidate lists (strings, maybe 2 letters).
    Returns best total log-prob (segments scored independently: dividers break the context)."""
    total = 0.0
    for seg in segs:
        states = {'': 0.0}
        for cands in seg:
            new = {}
            for h, sc in states.items():
                for cand in cands:
                    s2 = sc; hh = h
                    for ch in cand:
                        s2 += model.lp(hh[-2:], ch); hh = (hh + ch)[-2:]
                    if s2 > new.get(hh, -1e18): new[hh] = s2
            states = new
        total += max(states.values())
    return total

def cands_for(g, script, shift=0, atbash=False):
    t = TYPES[g['type']]
    lm = t['lm']
    A = ALPHA[script]
    if lm == '*' or lm is None:
        base = list(A)
    else:
        base = lm[script]
    if script == 'lat' and (shift or atbash):
        out = []
        for c in base:
            s = ''
            for ch in c:
                i = A.index(ch)
                s += A[25 - i] if atbash else A[(i + shift) % 26]
            out.append(s)
        return out
    return base

def segments(glyph_seq, script, **kw):
    segs, cur = [], []
    for g in glyph_seq:
        if g is None or g['type'] in ('×', '+'):
            if cur: segs.append(cur); cur = []
            continue
        cur.append(cands_for(g, script, **kw))
    if cur: segs.append(cur)
    return segs

# The main text as a sequence with dividers (None marks a divider). × are dividers.
seq = []
for g in main:
    seq.append(None if g['type'] == '×' else g)
letters = [g for g in seq if g is not None]
div_pos = [i for i, g in enumerate(seq) if g is None]
nglyph = len(letters)

def shuffled_seq():
    pool = letters[:]; random.shuffle(pool)
    it = iter(pool)
    return [None if g is None else next(it) for g in seq]
