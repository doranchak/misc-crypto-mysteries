"""Word-level check: what is the longest real word that can be read anywhere in the plaque?

Word lists come from the same corpora as lang_tests.py (words seen at least 5 times, after the
same normalisation). Every glyph may take any of its candidate letters. We find the longest
dictionary word spelled by consecutive glyphs (dividers × break words), and compare with
(a) 1000 shuffles of the plaque's glyphs and (b) 300 windows of real text of the same length,
each letter given as many extra random candidates as a random plaque glyph has.

Usage: python3.11 word_tests.py CORPUS_DIR > ../results/word_tests.txt
"""
import json, os, random, re, sys
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import common as LT  # noqa: E402  (candidates, normalisation, shuffles)

random.seed(7)
CORP = sys.argv[1]
WORDFILES = {'Latin (Wikipedia la)': ('wiki_la.txt', 'lat'), 'English (Wikipedia en)': ('wiki_en.txt', 'lat'),
             'Greek, Koine (SBL Greek NT)': ('sblgnt.txt', 'grc'), 'Greek, modern (Wikipedia el)': ('wiki_el.txt', 'grc'),
             'Bulgarian (Wikipedia bg)': ('wiki_bg.txt', 'cyr'), 'Russian (Wikipedia ru)': ('wiki_ru.txt', 'cyr')}

def build_trie(words):
    root = {}
    for w in words:
        n = root
        for ch in w:
            n = n.setdefault(ch, {})
        n['$'] = w
    return root

def longest(segs, trie):
    best = ''
    for seg in segs:
        for i in range(len(seg)):
            stack = [(trie, i)]
            while stack:
                node, j = stack.pop()
                if '$' in node and len(node['$']) > len(best):
                    best = node['$']
                if j >= len(seg):
                    continue
                for cand in seg[j]:
                    n = node; ok = True
                    for ch in cand:
                        if ch in n: n = n[ch]
                        else: ok = False; break
                    if ok: stack.append((n, j + 1))
    return best

out = {}
print('Longest dictionary word readable in consecutive glyphs (any candidate letter per glyph).')
print(f"{'language':32s} {'plaque':>6s} {'shuffles: mean / share >= plaque':>34s} {'real text, same freedom: mean / share <= plaque':>48s}")
for label, (fn, script) in WORDFILES.items():
    raw = open(os.path.join(CORP, fn), encoding='utf-8', errors='replace').read()
    if fn == 'sblgnt.txt':
        raw = re.sub(r'[A-Za-z0-9:]+', ' ', raw)
    toks = [LT.norm(t, script) for t in re.split(r'\s+', raw)]
    cnt = Counter(t for t in toks if len(t) >= 3)
    words = [w for w, c in cnt.items() if c >= 5]
    trie = build_trie(words)
    real_w = longest(LT.segments(LT.seq, script), trie)
    sh = [len(longest(LT.segments(LT.shuffled_seq(), script), trie)) for _ in range(1000)]
    # real text with the same freedom
    letters = [g for g in LT.seq if g is not None]
    ncands = [len(LT.cands_for(g, script)) for g in letters]
    A = LT.ALPHA[script]
    norm_text = LT.norm(raw, script)[-80000:]
    gen = []
    for _ in range(300):
        i = random.randrange(0, len(norm_text) - len(letters))
        seg = []
        for ch in norm_text[i:i + len(letters)]:
            k = random.choice(ncands)
            seg.append([ch] + random.sample([c for c in A if c != ch], min(k - 1, len(A) - 1)))
        gen.append(len(longest([seg], trie)))
    L = len(real_w)
    print(f"{label:32s} {L:6d} {sum(sh)/len(sh):18.2f} / {sum(1 for x in sh if x >= L)/len(sh):.3f} "
          f"{sum(gen)/len(gen):26.2f} / {sum(1 for x in gen if x <= L)/len(gen):.3f}    ({len(words)} words in list; plaque's longest: '{real_w}')")
    out[label] = dict(plaque_len=L, plaque_word=real_w, shuffle_mean=round(sum(sh) / len(sh), 2),
                      shuffle_share_ge=round(sum(1 for x in sh if x >= L) / len(sh), 3),
                      real_mean=round(sum(gen) / len(gen), 2), real_share_le=round(sum(1 for x in gen if x <= L) / len(gen), 3),
                      nwords=len(words))
json.dump(out, open(os.path.join(ROOT, 'results', 'word_tests.json'), 'w'), ensure_ascii=False, indent=1)
