#!/usr/bin/env python3
"""Solve u/deathbyandroid's r/codes 1dqm5xm two-layer cipher.

Layer |n| : one symbol, n = 0..31  (A=0 .. Z=25, 26=',', 27='.', 31='-').
Layer (n) : one letter pair from a 30-entry table, n = 0..29.

Which pairs get merged follows byte-pair-encoding priority: within a word,
the applicable pair with the LOWEST code is merged first, then the next,
and so on.  This script

  1. parses the posted transcript (work/ciphertext.txt),
  2. decodes it with the crib-derived pair table,
  3. checks every word against the BPE rule and against plain greedy
     left-to-right matching,
  4. compares the result letter by letter with the source press release,
  5. works out which pairs could sit in the 8 codes that were never used,
  6. writes work/results.json.

Run:  python3 solve.py
"""
import json
import os
import re
from collections import Counter, defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
WORK = os.path.join(HERE, "work")

PUNCT = {26: ",", 27: ".", 31: "-"}          # 28-30 never used
PAIRS = {                                     # crib-derived; 8 codes never used
    0: "AT", 1: "NO", 2: "HE", 3: "TH", 4: "CH", 5: "SH", 6: "GH", 7: "EN",
    10: "IE", 12: "LL", 16: "IT", 19: "IS", 20: "AN", 21: "TE", 22: "ST",
    23: "FF", 24: "IA", 25: "OU", 26: "EA", 27: "ON", 28: "TO", 29: "OF",
}
UNUSED = [8, 9, 11, 13, 14, 15, 17, 18]


def tokens(ct):
    out = []
    for a, b, c in re.findall(r"\|(\d+)\||\((\d+)\)|(.)", ct, re.S):
        if a:
            n = int(a)
            out.append(("L", n, chr(65 + n) if n < 26 else PUNCT.get(n, "?")))
        elif b:
            n = int(b)
            out.append(("B", n, PAIRS.get(n, "??")))
        else:
            out.append(("O", None, c))
    return out


def runs_of(toks):
    """Maximal runs of encoded tokens (a word, or a word plus , . -)."""
    runs, cur = [], []
    for t in toks:
        if t[0] == "O":
            if cur:
                runs.append(cur)
                cur = []
        else:
            cur.append(t)
    if cur:
        runs.append(cur)
    return runs


def bpe(word, rank):
    sy = list(word)
    while True:
        best = None
        for i in range(len(sy) - 1):
            p = sy[i] + sy[i + 1]
            if p in rank and (best is None or rank[p] < rank[best]):
                best = p
        if best is None:
            return sy
        out, i = [], 0
        while i < len(sy):
            if i < len(sy) - 1 and sy[i] + sy[i + 1] == best:
                out.append(best)
                i += 2
            else:
                out.append(sy[i])
                i += 1
        sy = out


def greedy(word, rank):
    out, i = [], 0
    while i < len(word):
        if word[i:i + 2] in rank:
            out.append(word[i:i + 2])
            i += 2
        else:
            out.append(word[i])
            i += 1
    return out


def main():
    ct = open(os.path.join(WORK, "ciphertext.txt"), encoding="utf-8").read()
    toks = tokens(ct)
    plain = "".join(t[2] for t in toks)

    L = [t[1] for t in toks if t[0] == "L"]
    B = [t[1] for t in toks if t[0] == "B"]
    print(f"|n| tokens: {len(L)}  range {min(L)}..{max(L)}  distinct {len(set(L))}")
    print(f"(n) tokens: {len(B)}  range {min(B)}..{max(B)}  distinct {len(set(B))}")
    print(f"pass-through characters: {''.join(sorted({t[2] for t in toks if t[0]=='O'}))!r}")

    rank = {v: k for k, v in PAIRS.items()}
    runs = runs_of(toks)
    segs = [("".join(t[2] for t in r), [t[2] for t in r]) for r in runs]
    bpe_ok = sum(bpe(w, rank) == s for w, s in segs)
    gr_ok = sum(greedy(w, rank) == s for w, s in segs)
    greedy_fail = [w for w, s in segs if greedy(w, rank) != s]
    print(f"words: {len(segs)}   BPE-priority rule reproduces {bpe_ok}   greedy left-to-right {gr_ok}")
    print("greedy gets wrong:", " ".join(greedy_fail))

    # evidence: words each pair code appears in
    evidence = defaultdict(list)
    for w, s in segs:
        w = w.rstrip(",.")
        for t in s:
            if len(t) == 2 and t in rank and w not in evidence[rank[t]]:
                evidence[rank[t]].append(w)
    uses = Counter(B)

    # compare with the source press release
    src = open(os.path.join(WORK, "source_sciencedaily_2024-06-27.txt"), encoding="utf-8").read()
    norm = lambda x: re.sub(r"[^A-Z0-9%]", "", x.upper())
    match = norm(src) == norm(plain)
    print(f"matches ScienceDaily/OSU release letter for letter: {match} ({len(norm(plain))} chars)")

    # which pairs could fill the unused codes without changing any word?
    letters = [chr(65 + i) for i in range(26)]
    present = Counter(w[i:i + 2] for w, _ in segs for i in range(len(w) - 1)
                      if w[i:i + 2].isalpha())
    possible = {}
    for k in UNUSED:
        ok = []
        for p in (a + b for a in letters for b in letters):
            if p in rank:
                continue
            r2 = dict(rank)
            r2[p] = k
            if all(bpe(w, r2) == s for w, s in segs):
                ok.append(p)
        possible[k] = ok
    blocked = sorted(p for p in possible[UNUSED[0]] if present[p])
    excluded = sorted(p for p in present if p not in rank and p not in blocked)
    print(f"each unused code: {len(possible[UNUSED[0]])} pairs fit; of those, in-text but always pre-empted: {blocked}")
    print(f"pairs ruled out because they occur unmerged: {len(excluded)}")

    res = {
        "plaintext": plain,
        "counts": {"letter_tokens": len(L), "pair_tokens": len(B), "words": len(segs),
                   "bpe_ok": bpe_ok, "greedy_ok": gr_ok},
        "punct": PUNCT,
        "pairs": {k: {"pair": v, "uses": uses[k], "words": evidence[k]} for k, v in sorted(PAIRS.items())},
        "unused_codes": UNUSED,
        "unused_possible_count": len(possible[UNUSED[0]]),
        "unused_preempted_in_text": blocked,
        "pairs_ruled_out": excluded,
        "greedy_fails": greedy_fail,
        "source_match": match,
    }
    with open(os.path.join(WORK, "results.json"), "w") as f:
        json.dump(res, f, indent=1)
    print("\n" + plain)


if __name__ == "__main__":
    main()
