"""screen_window.py: irregular-Caesar screen. For each notice and each shift window {k..k+w-1} (w=2,3; alphabets 26/25,
Caesar or Atbash direction), count the share of cipher-word letters (words of length>=4) for which SOME choice of shifts
gives a lexicon word. Compares against the same notice with letters shuffled (null). Writes results/screen_window.tsv."""
import sys, os, re, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from screen import load_trans, clean, words, good, LEX, AL26, AL25
PRE = set()
for w in LEX:
    for i in range(1, len(w) + 1): PRE.add(w[:i])
def cands(c, al, ks, atb):
    if c not in al: return [c]
    i = al.index(c); n = len(al)
    return sorted({al[(k - i) % n] if atb else al[(i - k) % n] for k in ks})
def matches(word, al, ks, atb):
    out = []
    def rec(j, pre):
        if j == len(word):
            if pre in LEX and LEX[pre][0] + 20 * LEX[pre][1] >= 3: out.append(pre)
            return
        for p in cands(word[j], al, ks, atb):
            q = pre + p
            if q in PRE: rec(j + 1, q)
            if len(out) > 5: return
    rec(0, ''); return out
def cover(cw, al, ks, atb):
    L = sum(len(w) for w in cw); c = 0; dec = []
    for w in cw:
        m = matches(w, al, ks, atb)
        if m: c += len(w); dec.append(m[0])
        else: dec.append('·' + w)
    return c / L if L else 0, dec
def main():
    rows = load_trans(); out = open('results/screen_window.tsv', 'w'); hits = []
    random.seed(1)
    for idx in sorted(rows):
        r = rows[idx]; t = clean(r['text'])
        ws = [w.lower() for w in words(t)]
        cw = [w for w in ws if len(w) >= 4 and w.isalpha() and not good(w)]
        if len(cw) < 2: continue
        best = (0, None, None)
        for al, an in ((AL26, '26'), (AL25, '25')):
            for atb in (False, True):
                for w in (2, 3):
                    for k in range(len(al)):
                        ks = [(k + j) % len(al) for j in range(w)]
                        if not atb and 0 in ks: continue
                        cv, dec = cover(cw, al, ks, atb)
                        if cv > best[0]: best = (cv, f"{'atb' if atb else 'shift'}{an} {ks}", dec)
        if best[1] is None: continue
        # null: shuffle letters across the cipher words, same system
        sysd = best[1]; atb = sysd.startswith('atb'); al = AL26 if '26' in sysd else AL25
        ks = [int(x) for x in re.findall(r'\d+', sysd.split(' ', 1)[1])]
        allc = list(''.join(cw)); nulls = []
        for _ in range(5):
            random.shuffle(allc); pos = 0; sh = []
            for w in cw: sh.append(''.join(allc[pos:pos + len(w)])); pos += len(w)
            nulls.append(cover(sh, al, ks, atb)[0])
        nm = sum(nulls) / len(nulls)
        out.write(f"{idx}\t{r['date']}\t{r['sig']}\t{best[0]:.2f}\t{nm:.2f}\t{best[1]}\t{' '.join(best[2])}\n")
        if best[0] >= 0.6 and best[0] - nm >= 0.35:
            hits.append((idx, r['date'], r['sig'], best[0], nm, best[1], ' '.join(best[2])[:160]))
    out.close()
    for h in hits: print(*h[:3], f'{h[3]:.2f}/{h[4]:.2f}', h[5], '|', h[6])
    print(len(hits), 'hits')
if __name__ == '__main__': main()
