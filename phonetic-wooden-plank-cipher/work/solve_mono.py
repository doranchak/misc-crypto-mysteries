#!/usr/bin/env python3
"""Pattern-word solver for the carved plank (each glyph = one letter).

Usage: solve_mono.py <freqlist> [topN] [variant] [strip|nostrip] [extra words...]
Prints only scores + plaintext of the top solutions (all words are dictionary words,
so the output is language by construction).
"""
import sys, math, collections

T = {
 'base': [
  'Y2 IU LA V1 DT SS', 'BS SS B1 FT HH HK', 'DT HH HK CC DB FT LA FT', 'HH HK TB HH',
  'V2 HH V1 HK LA BX HH', 'PI FT SS AN LA FT LA HK', 'TB IU',
  'PI HH V1 HK LA V2 CC HH V1 TB SS', 'Y2 FT CC TB CC Y2 SS'],
}

def load(fn, maxn=50000, minlen=1):
    d = {}
    for i, line in enumerate(open(fn, encoding='utf-8')):
        if i >= maxn: break
        w, c = line.split()
        w = w.lower()
        if not w.isalpha(): continue
        d[w] = d.get(w, 0) + int(c)
    return d

def pattern(seq):
    m = {}; return tuple(m.setdefault(s, len(m)) for s in seq)

def main():
    fn = sys.argv[1]; topn = int(sys.argv[2]) if len(sys.argv) > 2 else 20
    var = sys.argv[3] if len(sys.argv) > 3 else 'base'
    strip = (sys.argv[4] == 'strip') if len(sys.argv) > 4 else False
    words = [w.split() for w in T[var]]
    dic = load(fn)
    for extra in sys.argv[5:]:          # optional extra words (e.g. phonetic spellings)
        dic[extra] = dic.get(extra, 0) + 50
    tot = sum(dic.values())
    bypat = collections.defaultdict(list)
    for w, c in dic.items():
        if strip:
            import unicodedata
            w2 = ''.join(ch for ch in unicodedata.normalize('NFD', w) if unicodedata.category(ch) != 'Mn')
        else:
            w2 = w
        bypat[(len(w2), pattern(w2))].append((w2, math.log(c / tot)))
    cands = []
    for cw in words:
        lst = bypat.get((len(cw), pattern(cw)), [])
        lst.sort(key=lambda x: -x[1])
        cands.append(lst)
    order = sorted(range(len(words)), key=lambda i: (len(cands[i]), -len(words[i])))
    for i in order:
        print('word', i, ' '.join(words[i]), 'candidates', len(cands[i]), file=sys.stderr)
    best = []
    floor = [max((s for _, s in c), default=-99) for c in cands]
    def rec(k, mp, inv, score, chosen):
        if k == len(order):
            best.append((score, dict(chosen)))
            best.sort(key=lambda x: -x[0]); del best[topn * 5:]
            return
        # bound
        if len(best) >= topn * 5:
            ub = score + sum(floor[order[j]] for j in range(k, len(order)))
            if ub < best[-1][0]: return
        i = order[k]; cw = words[i]
        for w, s in cands[i]:
            ok = True; added = []
            for c, p in zip(cw, w):
                if c in mp:
                    if mp[c] != p: ok = False; break
                elif p in inv:
                    ok = False; break
                else:
                    mp[c] = p; inv[p] = c; added.append(c)
            if ok:
                chosen[i] = w
                rec(k + 1, mp, inv, score + s, chosen)
                del chosen[i]
            for c in added:
                del inv[mp[c]]; del mp[c]
    rec(0, {}, {}, 0.0, {})
    seen = set()
    for sc, ch in best[:topn]:
        txt = ' '.join(ch[i] for i in range(len(words)))
        if txt in seen: continue        # accent-stripped duplicates
        seen.add(txt)
        print(f'{sc:8.1f}  {txt}')

main()
