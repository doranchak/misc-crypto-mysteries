"""Repeat-preserving nulls for the word-level tests: shuffle the glyphs of the independent words,
then rebuild the repeated words (CDBA x2, EGHIAC/EGHJAC, IAE/IAU) from their partners, so the null keeps
the same repetition structure as the wall text but carries no language.
usage: python repeat_null.py <lang> <mode plain|anagram> <variant as|rev|bous_odd> <n> <out.json>"""
import sys, json, random
sys.path.insert(0, __import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from solve_lib import *
lang, mode, variant, nn, out = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4]), sys.argv[5]
m = load(lang)
L = lines_words(); lineno = [i for i, ln in enumerate(L) for w in ln]; words = [w for ln in L for w in ln]
# dependent word -> (source word index, {position: own glyph})
dep = {}
for j, w in enumerate(words):
    for i in range(j):
        s = words[i]
        if len(s) == len(w) and sum(a != b for a, b in zip(s, w)) <= 1 and i not in dep:
            dep[j] = (i, {k: w[k] for k in range(len(w)) if w[k] != s[k]}); break
print('dependent words:', {words[j]: words[i] for j, (i, _) in dep.items()})
def transform(ws):
    if variant == 'rev': return [w[::-1] for w in ws]
    if variant == 'bous_odd': return [w if lineno[k] % 2 else w[::-1] for k, w in enumerate(ws)]
    return ws
kw = dict(restarts=80, iters=20000) if mode == 'anagram' else dict(restarts=40)
real = sa_words(m, transform(words), mode, **kw)
scores = []
for k in range(nn):
    r = random.Random(1000 + k)
    indep = [j for j in range(len(words)) if j not in dep]
    pool = list(''.join(words[j] for j in indep)); r.shuffle(pool)
    new = list(words); p = 0
    for j in indep: new[j] = ''.join(pool[p:p + len(words[j])]); p += len(words[j])
    for j, (i, edits) in sorted(dep.items()):
        w = list(new[i])
        for pos, g in edits.items(): w[pos] = g
        new[j] = ''.join(w)
    scores.append(sa_words(m, transform(new), mode, seed=k + 7, **kw)[0])
    print(k, round(scores[-1], 1), flush=True)
json.dump({'lang': lang, 'mode': mode, 'variant': variant, 'real': real, 'null': scores}, open(out, 'w'), ensure_ascii=False)
import statistics as st
print('real', round(real[0], 1), 'null mean', round(st.mean(scores), 1), 'sd', round(st.pstdev(scores), 1), 'max', round(max(scores), 1), 'z', round((real[0] - st.mean(scores)) / st.pstdev(scores), 1))
