"""Step 5: are the scroll words disguised real words? Per-word tests vs English-like gibberish,
plus checks of specific forum claims (ASCII 666, FTL names, frequency-order 'NEAR U...',
forum anagram 'solutions')."""
import sys, json, random, collections, math
sys.path.insert(0, '.')
from common import *
import numpy as np

top = [w for w, c in load_words(60000)]
TOP20 = set(top[:20000]); TOP60 = set(top)
web2 = {l.strip().upper() for l in open('/usr/share/dict/web2') if l.strip().isalpha()}
DICT = {w for w in TOP20 if len(w) > 1 or w in ('A', 'I', 'O')}
sig = collections.defaultdict(set)
for w in DICT: sig[''.join(sorted(w))].add(w)
bylen = collections.defaultdict(list)
for w in DICT: bylen[len(w)].append(w)

def lev(a, b):
    prev = list(range(len(b) + 1))
    for i, ca in enumerate(a, 1):
        cur = [i]
        for j, cb in enumerate(b, 1):
            cur.append(min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + (ca != cb)))
        prev = cur
    return prev[-1]

def edits1(w):
    sp = [(w[:i], w[i:]) for i in range(len(w) + 1)]
    return ({a + b[1:] for a, b in sp if b} | {a + b[1] + b[0] + b[2:] for a, b in sp if len(b) > 1}
            | {a + c + b[1:] for a, b in sp if b for c in A} | {a + c + b for a, b in sp for c in A})

def word_feats(w):
    an = sorted(sig.get(''.join(sorted(w)), set()) - {w})
    rev = w[::-1] in DICT and w[::-1] != w
    nb = sorted(x for x in edits1(w) if x in DICT and x != w)
    return dict(is_word=w in DICT, anagram=bool(an), anagrams=an[:6], reversed_word=rev,
                dist1=bool(nb), neighbours=nb[:8])

def text_feats(words):
    F = [word_feats(w) for w in words]
    return dict(words=sum(f['is_word'] for f in F), anagram=sum(f['anagram'] for f in F),
                reversed=sum(f['reversed_word'] for f in F),
                dist1=sum(f['dist1'] for f in F)), F

if __name__ == '__main__':
    out = {}
    s, F = text_feats(CT_WORDS)
    out['scroll'] = s; out['scroll_words'] = {w: f for w, f in zip(CT_WORDS, F)}
    for w, f in zip(CT_WORDS, F): print(w, f)
    print('SCROLL', s)
    gib = Gibberish(seed=33); N = 1000
    G = [text_feats(gib.text(allow_real=True))[0] for _ in range(N)]
    out['null'] = {k: dict(mean=float(np.mean([g[k] for g in G])), sd=float(np.std([g[k] for g in G])),
                           frac_ge=float(np.mean([g[k] >= s[k] for g in G]))) for k in s}
    for k in s: print(f"{k:10s} scroll {s[k]:.2f}  gibberish {out['null'][k]['mean']:.2f}±{out['null'][k]['sd']:.2f}  P(null>=scroll) {out['null'][k]['frac_ge']:.3f}")

    # ---- forum claim: ASCII sum of AQUANTANA = 666 ----
    sums = [sum(ord(c) for c in w) for w in CT_WORDS]
    print('uppercase ASCII sums', dict(zip(CT_WORDS, sums)))
    hits = 0; T = 5000; rnd = random.Random(4)
    for _ in range(T):
        ws_ = gib.text(allow_real=True)
        hits += any(sum(ord(c) for c in w) == 666 for w in ws_)
    out['ascii666'] = dict(sums=dict(zip(CT_WORDS, sums)), p_any_word_666=hits / T)
    print('P(some word of a 12-word gibberish text sums to 666) =', hits / T)

    # ---- forum claim: FTL staff names spelled from the scroll letters ----
    letters_true = set(CT); letters_bug = letters_true | {'J'}
    names = 'WAYNE NANCY DOUG DENNIS MIKE NEWTON ANDY JAROS BRUCE'.split()
    out['ftl_names'] = {n: dict(true_text=set(n) <= letters_true, with_bug_J=set(n) <= letters_bug) for n in names}
    print('FTL names spellable from true text:', {n: v['true_text'] for n, v in out['ftl_names'].items()})
    pn = [l.strip().upper() for l in open('/usr/share/dict/propernames') if l.strip().isalpha()]
    frac = np.mean([set(n) <= letters_true for n in pn])
    out['propernames_spellable_frac'] = float(frac)
    print(f'{frac:.1%} of {len(pn)} names in /usr/share/dict/propernames are spellable the same way (letters reused)')

    # ---- forum claim: letter-frequency order reads "NEAR U ..." ----
    cnt = collections.Counter(CT)
    groups = collections.defaultdict(list)
    for c, n in cnt.items(): groups[n].append(c)
    out['freq_groups'] = {n: sorted(groups[n]) for n in sorted(groups, reverse=True)}
    print('frequency groups (ties can be ordered freely):', out['freq_groups'])

    # ---- forum anagram 'solutions' are exact anagrams? ----
    forum = {
      'Paul Stevens 2003': 'Yes, some men now beware any unique, quick, dark Dragon. Nary a fun exit.',
      'demo 2003': 'energy square none ya medium ninjas a ye box quick unknown afterward',
      'Gandalf 2010': 'WANDERER MANY SQUEAKS GRANT AN UNIQUE CORBUM I DO A NEW FINE ONYX KEY',
      'Gandalf 2010 (b)': 'U SCAN NUMBER OF WORD ANYWAY MAKING A QUERIED ANNEXE KEY NON SEQUITUR',
    }
    base = collections.Counter(CT)
    out['forum_anagrams'] = {}
    for who, t in forum.items():
        c2 = collections.Counter(x for x in t.upper() if x.isalpha())
        diff = {k: c2[k] - base[k] for k in set(c2) | set(base) if c2[k] != base[k]}
        out['forum_anagrams'][who] = dict(text=t, exact=not diff, diff=diff)
        print(who, 'exact' if not diff else f'NOT exact {diff}')
    json.dump(out, open('out_wordtests.json', 'w'), indent=1, default=list)
