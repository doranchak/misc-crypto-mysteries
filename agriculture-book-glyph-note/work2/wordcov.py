"""Word statistics of azsolve27 best solutions: share of letters inside words found in a Czech word list
(word frequency >= 5 in the subtitle sample) and how many words of length >= 4 are real Czech words.
Prints numbers only. usage: wordcov.py CZECH_WORDS_TXT best1.txt best2.txt ..."""
import re, collections, sys
cnt = collections.Counter(open(sys.argv[1]).read(40_000_000).split()); vocab = {w for w, c in cnt.items() if c >= 5}
for fn in sys.argv[2:]:
    lines = open(fn).read().split('\n'); i = [k for k, l in enumerate(lines) if l.startswith('RANK 0')][0]
    pt = [m.group(1) for l in lines[i + 1:i + 4] for m in [re.match(r'^\w+\s+([a-z_]+)$', l.strip())] if m and len(m.group(1)) >= 500][0]
    ws = [w for w in pt.split('_') if w]; inv = [w for w in ws if w in vocab]
    l4 = [w for w in ws if len(w) >= 4]; i4 = [w for w in l4 if w in vocab]
    print(fn.split('/')[-1].replace('best27_', '').replace('.txt', ''), lines[i].split()[3], round(sum(map(len, inv)) / sum(map(len, ws)), 3), f'{len(i4)}/{len(l4)}')
