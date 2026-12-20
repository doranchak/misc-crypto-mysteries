# Cipher 2: blind decode with rank-only (Zipf) word weights, as the in-page JS decoder does (counts only)
import os, re, sys, math, difflib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import c2_solve as S
base = S.base
ct = open(os.path.join(base, 'results/c2_ciphertext.txt')).read().strip()
bits = S.unfold(ct)
letters = re.sub(r'[^A-Z]', '', open(os.path.join(base, 'private/plaintext_yefim.txt')).read().upper())
rows = [l.split('\t')[0].upper() for l in open(os.path.join(base, 'work/count_1w_top50k.txt'))]
rows = [w for w in rows if w.isalpha() and (len(w) > 1 or w in ('A', 'I'))]
for top in (20000, 30000):
    words = {}
    for r, w in enumerate(rows[:top]):
        code = ''.join(S.CODE[c] for c in w)
        lp = -math.log(r + 10)          # Zipf-like weight from the rank alone
        if code not in words or words[code][1] < lp: words[code] = (w, lp)
    dec = ''.join(S.viterbi(bits, words, 14)).upper()
    sm = difflib.SequenceMatcher(None, dec, letters, autojunk=False)
    print(top, 'zipf letter accuracy', round(sum(b.size for b in sm.get_matching_blocks()) / len(letters), 3))
open(os.path.join(base, 'work/words20k.txt'), 'w').write(' '.join(rows[:20000]))
