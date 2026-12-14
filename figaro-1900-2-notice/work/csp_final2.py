"""Same CSP, but each word may be skipped (wildcard) one at a time; reports solutions per language
and the forced letters of the skipped word."""
import sys
sys.argv = sys.argv[:2]
exec(open('csp_final.py').read().split("for lang in")[0])
for lang in ['pt', 'it', 'es', 'fr', 'en']:
    lex = load(lang)
    cands = [[w for w in lex if len(w) == len(s) and pat(w) == pat(s)] for s in WORDS]
    for skip in range(len(WORDS)):
        idx = [i for i in range(len(WORDS)) if i != skip]
        order = sorted(idx, key=lambda i: len(cands[i]))
        sols = []
        def rec(k, m, chosen):
            if k == len(order):
                sols.append((dict(chosen), m)); return
            i = order[k]
            for w in cands[i]:
                m2 = merge(m, WORDS[i], w)
                if m2 is not None:
                    chosen[i] = w; rec(k+1, m2, chosen); del chosen[i]
        rec(0, {}, {})
        if sols:
            print(lang, 'skip', skip, 'solutions', len(sols))
            sols.sort(key=lambda x: -sum(lex[x[0][i]] for i in idx if i != 2))
            for s, m in sols[:5]:
                print('    ', ' '.join(s.get(i, ''.join(m.get(x, '?') for x in WORDS[i]).upper()) for i in range(len(WORDS))))
