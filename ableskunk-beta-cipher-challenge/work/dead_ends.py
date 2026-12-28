"""Re-runs the hypotheses tried on Part II before the Job 18:18 decimation was tested; writes ../results/dead_ends.json.
Score = mean quadgram log10 probability (English ~ -4.0 to -4.5, random letters ~ -7; best-key optimisation of
random text reaches ~ -5.2 for substitution, ~ -6.2 for one-parameter families)."""
import sys, json, random, re
sys.path.insert(0, '/Users/doranchak/projects/github/misc-crypto-mysteries/ableskunk-beta-cipher-challenge/work')
import lm, keytest, runkey_scan, monosolve, vig_periodic
from wordshift_viterbi import viterbi
C = open('../src/ciphertext.txt').read().split('II.')[1].strip()
R = {}
# 1. hint-derived keywords, Vigenere/Beaufort/variant, repeating + autokey
res = []
for k in keytest.keys:
    for m in ('vig', 'beau', 'var'):
        for f, name in ((keytest.dec, 'repeating'), (keytest.autokey, 'plaintext-autokey'), (keytest.autokeyc, 'ciphertext-autokey')):
            res.append((lm.score(f(C, k, m)), k[:20], m, name))
res.sort(reverse=True); R['hint_keywords_vigenere_family'] = {'tested': len(res), 'best': res[0]}
# 2. KJV Bible as running key, every offset
kjv = '/private/tmp/claude-501/s/386591563603/scratchpad/corp/pg10.txt'
r = runkey_scan.scan(open(kjv, encoding='utf-8', errors='ignore').read(), W=80, top=1, label='KJV (Gutenberg #10)')
R['kjv_running_key_all_offsets'] = sorted([(x[0], x[1], int(x[2])) for x in r], reverse=True)[0]
# 3. periodic Vigenere family, periods 1-30
out = []
for p in range(1, 31):
    for m in ('vig', 'beau', 'var'):
        s, k, pt = vig_periodic.solve(C, p, m); out.append((s, p, m, k))
out.sort(reverse=True); R['periodic_vigenere_p1_30'] = out[0]
# 4. simple substitution on the high-IC first 159 letters (vs shuffled)
s1 = monosolve.solve(C[:159], 20)[0]
l = list(C[:159]); random.seed(2); random.shuffle(l); s2 = monosolve.solve(''.join(l), 20)[0]
R['simple_substitution_first159'] = {'real': s1, 'shuffled': s2}
# 5. per-word Caesar with word breaks removed (the OP's earlier method), Viterbi over shift changes
vw = []
for pen in (3.0, 4.0, 5.0):
    sc = viterbi(C, pen=pen)[0]; l = list(C); random.seed(5); random.shuffle(l); scn = viterbi(''.join(l), pen=pen)[0]
    vw.append({'switch_penalty': pen, 'real': sc, 'shuffled': scn})
R['per_word_caesar_viterbi'] = vw
# 6. homophonic (26 cipher letters many-to-one) with AZdecrypt 5-grams: see az_*.txt
def azbest(fn):
    t = open(fn).read(); m = re.search(r'score ([\d.]+)', t); return float(m.group(1)) if m else None
R['homophonic_azsolve'] = {'real': azbest('../results/az_p2_nums.txt'), 'shuffled': azbest('../results/az_p2_shuffled_nums.txt'),
                           'reversed': azbest('../results/az_p2_reversed_nums.txt')}
json.dump(R, open('../results/dead_ends.json', 'w'), indent=1, default=float)
for k, v in R.items(): print(k, v)
