"""Letter and digit statistics for the cipher segments.
Usage: python3.11 -I work/stats.py -> results/stats.json
"""
import json, collections, math, random
S = json.load(open('results/segments.json'))
ENG = dict(zip('ABCDEFGHIJKLMNOPQRSTUVWXYZ', [8.17,1.49,2.78,4.25,12.70,2.23,2.02,6.09,6.97,0.15,0.77,4.03,2.41,6.75,7.51,1.93,0.10,5.99,6.33,9.06,2.76,0.98,2.36,0.15,1.97,0.07]))
def ioc(s):
    c = collections.Counter(s); n = len(s)
    return sum(v*(v-1) for v in c.values())/(n*(n-1)) if n > 1 else 0
allL = ''.join(S[p]['letters'] for p in sorted(S))
res = {'n_letters': len(allL), 'ioc_all': ioc(allL)}
c = collections.Counter(allL)
res['freq'] = {k: round(100*c[k]/len(allL), 2) for k in sorted(c, key=lambda k: -c[k])}
print('letters', len(allL), 'IoC %.4f' % ioc(allL), '(English ~0.066, random 26 = 0.0385)')
print('freq %:', ' '.join(f'{k}{v}' for k, v in res['freq'].items()))
vow = sum(c[v] for v in 'AEIOU')/len(allL)
print('vowel share AEIOU %.3f (English ~0.38)' % vow)
res['vowel_share'] = vow
# IoC expected from this unigram distribution = same as observed; compare with English unigram
print('IoC of English unigram distribution %.4f' % sum((v/100)**2 for v in ENG.values()))
res['per_page'] = {}
for p in sorted(S):
    L = S[p]['letters']
    if len(L) > 50:
        res['per_page'][p] = {'n': len(L), 'ioc': round(ioc(L), 4)}
        print(p, len(L), 'IoC %.4f' % ioc(L))
# vowel/consonant alternation: probability next letter is vowel given current vowel/consonant
VV = VC = CV = CC = 0
for p in sorted(S):
    for seg in S[p]['cipher_segments']:
        w = ''.join(ch for ch in seg if ch.isalpha())
        for a, b in zip(w, w[1:]):
            av, bv = a in 'AEIOU', b in 'AEIOU'
            if av and bv: VV += 1
            elif av: VC += 1
            elif bv: CV += 1
            else: CC += 1
print('P(V|V)=%.3f P(V|C)=%.3f' % (VV/(VV+VC), CV/(CV+CC)))
res['P_V_given_V'] = VV/(VV+VC); res['P_V_given_C'] = CV/(CV+CC)
# doubled letters
dbl = sum(1 for p in S for seg in S[p]['cipher_segments'] for a, b in zip(seg, seg[1:]) if a == b and a.isalpha())
print('doubled letters', dbl, 'expected at IoC', round(ioc(allL)*len(allL), 1))
res['doubles'] = dbl
# digits
allD = ''.join(''.join(S[p]['numbers']) for p in sorted(S))
cd = collections.Counter(allD)
print('digits', len(allD), {k: cd[k] for k in sorted(cd)})
chi = sum((cd[k]-len(allD)/10)**2/(len(allD)/10) for k in '0123456789')
print('digit chi2 vs uniform %.1f (df 9, 5%% crit 16.9)' % chi)
res['digits'] = {k: cd[k] for k in sorted(cd)}; res['digit_chi2'] = chi
json.dump(res, open('results/stats.json', 'w'), indent=1)
