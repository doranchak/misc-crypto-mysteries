# Cipher 2: blind-decode accuracy vs dictionary size and OOV penalty (counts only)
import os, re, sys, difflib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import c2_solve as S
base = S.base
ct = open(os.path.join(base, 'results/c2_ciphertext.txt')).read().strip()
bits = S.unfold(ct)
letters = re.sub(r'[^A-Z]', '', open(os.path.join(base, 'private/plaintext_yefim.txt')).read().upper())
for top in (3000, 5000, 10000, 20000, 50000):
    for pen in (8, 14, 20):
        words = S.load_words(os.path.join(base, 'work/count_1w_top50k.txt'), top)
        dec = ''.join(S.viterbi(bits, words, pen)).upper()
        sm = difflib.SequenceMatcher(None, dec, letters, autojunk=False)
        m = sum(b.size for b in sm.get_matching_blocks())
        print(f'top={top:6d} oov_pen={pen:3d} letter accuracy={m / len(letters):.3f}')
