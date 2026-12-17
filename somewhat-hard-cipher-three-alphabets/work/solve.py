"""Somewhat hard cipher (r/Cipher 1ylfpkj, u/Ok_Confusion7540).

1. Pattern-word search: for each line on its own, find word sequences from a
   frequency list (plus contractions) that fit ONE simple substitution
   (each cipher letter -> one plain letter, and no two cipher letters -> same
   plain letter).  The lone trailing letters (R, F) are left out of the search
   because the author says they are not ordinary words.
   Ranks readings by word frequency only and records where the chosen reading
   lands -> results/pattern_search.json (keys are built by build_keys.py).

Run:  /opt/homebrew/bin/python3.11 -I work/solve.py   (from the report folder)
"""
import json, math, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)

LINES = [
    "D JBOM D'FM LBW'E DE NDQJE R",
    "CT C HZDGB'S SHGB CS'W TZCY GBAXMH F",
    "TQWC JQY CVAQJCU OTC SLWTCK",
]

CONTRACTIONS = """i'm i've i'll i'd you're you've you'll you'd he's he'll he'd she's she'll she'd
it's it'll it'd we're we've we'll we'd they're they've they'll they'd that's that'll who's
what's where's there's here's how's let's don't doesn't didn't can't couldn't won't wouldn't
shouldn't isn't aren't wasn't weren't haven't hasn't hadn't mustn't needn't ain't o'clock y'all
ma'am could've would've should've might've must've""".split()


def load_words(n=50000):
    words = {}
    with open(os.path.join(HERE, "count_1w_top50k.txt")) as f:
        for i, line in enumerate(f):
            if i >= n:
                break
            w, c = line.split()
            words[w.upper()] = int(c)
    # single letters: only A and I are words
    for w in list(words):
        if len(w) == 1 and w not in ("A", "I"):
            del words[w]
    total = sum(words.values())
    lp = {w: math.log(c / total) for w, c in words.items()}
    # contractions: give them the frequency of the apostrophe-less form
    floor = min(lp.values())
    for c in CONTRACTIONS:
        k = c.upper()
        lp[k] = lp.get(k.replace("'", ""), floor)
    return lp


def pattern(w):
    seen, out = {}, []
    for ch in w:
        if ch == "'":
            out.append("'")
        else:
            seen.setdefault(ch, len(seen))
            out.append(seen[ch])
    return tuple(out)


def search(tokens, lp, top=10):
    by_pat = {}
    for w, s in lp.items():
        by_pat.setdefault(pattern(w), []).append((s, w))
    cands = []
    for t in tokens:
        c = sorted(by_pat.get(pattern(t), []), reverse=True)
        cands.append(c)
    order = sorted(range(len(tokens)), key=lambda i: len(cands[i]))
    best = []

    def rec(k, c2p, p2c, chosen, score):
        if k == len(order):
            best.append((score, [chosen[i] for i in range(len(tokens))]))
            return
        i = order[k]
        t = tokens[i]
        for s, w in cands[i]:
            add, ok = [], True
            for a, b in zip(t, w):
                if a == "'":
                    continue
                if a in c2p:
                    if c2p[a] != b:
                        ok = False
                        break
                elif b in p2c:
                    ok = False
                    break
                else:
                    c2p[a] = b
                    p2c[b] = a
                    add.append(a)
            if ok:
                chosen[i] = w
                rec(k + 1, c2p, p2c, chosen, score + s)
            for a in add:
                del p2c[c2p.pop(a)]

    rec(0, {}, {}, {}, 0.0)
    best.sort(reverse=True)
    return best, len(best), [len(c) for c in cands]


CHOSEN = [
    "I HOPE I'VE DON'T IT RIGHT",
    "IF I HAVEN'T THEN IT'S FAIR ENOUGH",
    "HOPE YOU ENJOYED THE CIPHER",
]


def main():
    lp = load_words()
    out = {"lines": []}
    for n, line in enumerate(LINES, 1):
        toks = line.split()
        trailing = None
        if len(toks[-1]) == 1 and n in (1, 2):
            trailing = toks[-1]
            toks = toks[:-1]
        allr, count, ncand = search(toks, lp)
        texts = [" ".join(ws) for s, ws in allr]
        rank = texts.index(CHOSEN[n - 1]) + 1 if CHOSEN[n - 1] in texts else None
        per_pos = [sorted({ws[i] for s, ws in allr}) for i in range(len(toks))]
        print(f"line {n}: {len(toks)} words, candidates per word {ncand}, "
              f"{count} consistent readings; chosen reading ranks {rank}")
        for s, ws in allr[:5]:
            print(f"   {s:8.2f}  {' '.join(ws)}")
        for i, ws in enumerate(per_pos):
            if len(ws) <= 12:
                print(f"   word {i+1} {toks[i]}: {len(ws)} options {ws}")
            else:
                print(f"   word {i+1} {toks[i]}: {len(ws)} options")
        out["lines"].append({
            "cipher": line, "words": toks, "trailing": trailing,
            "n_consistent": count, "candidates_per_word": ncand,
            "chosen": CHOSEN[n - 1], "chosen_rank": rank,
            "options_per_word": {f"{i+1}:{toks[i]}": (ws if len(ws) <= 40 else len(ws))
                                 for i, ws in enumerate(per_pos)},
            "top_unigram": [{"word_logp": round(s, 2), "text": " ".join(ws)}
                            for s, ws in allr[:20]],
        })
    with open(os.path.join(ROOT, "results", "pattern_search.json"), "w") as f:
        json.dump(out, f, indent=1)


if __name__ == "__main__":
    main()
