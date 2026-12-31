#!/usr/bin/env python3
"""Dictionary search: which English word combinations fit the sactech glyph
pattern?  Every glyph is a symbol id; a solution maps symbol -> letter
consistently across all words.  Distinct symbols must get distinct letters,
except that the two P-like glyphs (P1 = phi, P2 = rho) may share a letter
(model "homophone") or must differ (model "strict").

Word list: practicalcryptography English word counts (156k words) from the
kryptos cipher-generator folder.  Prints counts and top solutions only.
"""
import math, sys, itertools, json

WORDLIST = '/Users/doranchak/projects/github/kryptos/ciphers/cipher-generator/english_words__practicalcryptography_percentile_99.txt'

# symbol transcription (ids are arbitrary labels; '3' is the lone unknown)
LINES = [
    [['P1', 'A', 'S', 'S', 'P1', 'O', 'R', 'T'], ['U', 'S', 'A']],
    [['L', 'X3'], ['L', 'E', 'P2', 'T', 'O'], ['L', 'E', 'V', 'E', 'L', 'S']],
    [['G', 'E', 'T'], ['L', 'A', 'P2', 'T', 'O', 'P2'], ['I', 'N', 'S', 'U', 'R', 'A', 'N', 'C', 'E']],
]
WORDS = [w for line in LINES for w in line]

def load(minfreq):
    out = {}
    for ln in open(WORDLIST):
        w, c = ln.split()
        c = int(c)
        if c >= minfreq and w.isalpha():
            out[w] = c
    return out

def pattern_ok(word, syms):
    m = {}
    for ch, s in zip(word, syms):
        if s in m and m[s] != ch:
            return False
        m[s] = ch
    return True

def solve(words_freq, skip=(), allow_p_share=True, limit=2000000):
    total = sum(words_freq.values())
    slots = [i for i in range(len(WORDS)) if i not in skip]
    cands = {}
    for i in slots:
        syms = WORDS[i]
        L = len(syms)
        cands[i] = [(w, math.log10(words_freq[w] / total)) for w in words_freq
                    if len(w) == L and pattern_ok(w, syms)]
    # order: fewest candidates first, but prefer slots sharing symbols with earlier ones
    order = sorted(slots, key=lambda i: len(cands[i]))
    sols = []

    def consistent(mapping, inv, word, syms):
        new = []
        for ch, s in zip(word, syms):
            if s in mapping:
                if mapping[s] != ch:
                    return None
            else:
                owners = inv.get(ch, set())
                bad = [o for o in owners if o != s and not (allow_p_share and {o, s} == {'P1', 'P2'})]
                if bad:
                    return None
                new.append((s, ch))
        return new

    def rec(k, mapping, inv, score, chosen):
        if len(sols) >= limit:
            return
        if k == len(order):
            sols.append((score, dict(chosen)))
            return
        i = order[k]
        syms = WORDS[i]
        for w, lp in cands[i]:
            new = consistent(mapping, inv, w, syms)
            if new is None:
                continue
            seen = set()
            for s, ch in new:
                if s in seen or s in mapping:
                    # same symbol twice within the word is handled by pattern_ok
                    continue
                mapping[s] = ch
                inv.setdefault(ch, set()).add(s)
                seen.add(s)
            chosen[i] = w
            rec(k + 1, mapping, inv, score + lp, chosen)
            del chosen[i]
            for s in seen:
                ch = mapping.pop(s)
                inv[ch].discard(s)

    rec(0, {}, {}, 0.0, {})
    sols.sort(key=lambda t: -t[0])
    return cands, sols

if __name__ == '__main__':
    res = {}
    for minfreq in (1000, 100):
        wf = load(minfreq)
        for share in (True, False):
            # skip the 2-glyph word "L3" (unknown glyph) and LEPTO (not in the word list); both are read off afterwards
            cands, sols = solve(wf, skip=(2, 3), allow_p_share=share)
            key = f'minfreq{minfreq}_{"share" if share else "strict"}'
            top = []
            for sc, ch in sols[:10]:
                top.append({'score': round(sc, 2), 'words': [ch.get(i, '..') for i in range(len(WORDS))]})
            res[key] = {'vocab': len(wf), 'cands_per_word': {i: len(cands[i]) for i in cands}, 'n_solutions': len(sols), 'top': top}
            print(key, 'vocab', len(wf), 'cands', {i: len(cands[i]) for i in cands}, 'solutions', len(sols))
            for t in top[:5]:
                print('   ', t['score'], ' '.join(t['words']))
    json.dump(res, open(sys.argv[1] if len(sys.argv) > 1 else 'uniqueness.json', 'w'), indent=1)
