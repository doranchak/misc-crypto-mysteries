#!/usr/bin/env python3
"""Reproduce the solution of the two Vigenere lines on the Sans.rng wiki
"Unused Content" page (r/ciphers 1yfxp1i, u/No_Mathematician2271).

    python3 solve.py [wordlist]

wordlist: "word count" per line (default: the 50k OpenSubtitles list kept in
this repo under (unresolved)/mlh-cipher/work/data_en/en_50k.txt).

Steps
  1. verify both decryptions (keys HA and FANONSWAPSANS)
  2. read the period-2 key straight off "pt'z" = "it's"
  3. crib "the" under "lhr" -> key letters S A N
  4. brute-force keys: every English word + every run of 1-5 consecutive
     words of the wiki page, x 3 Vigenere variants x 3 key-advance rules.
     Prints scores and keys only (no junk candidate plaintexts).
"""
import math
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
C1 = "me vg s.mjd x- lhr ufbvb"   # under "Sans." (Dusttale: Obsessed Monster)
C2 = "pt'z tpml tv dpe"           # under "Fanon Swap Sans"


def crypt(text, key, decrypt=True, variant="vigenere", advance="letters"):
    """variant: vigenere (C=P+K), beaufort (C=K-P), variant (C=P-K).
    advance: letters = key moves only on letters; punct = also on
    punctuation; all = also on spaces."""
    k = [ord(c) - 65 for c in key.upper() if c.isalpha()]
    out, i = [], 0
    for ch in text:
        if ch.isalpha():
            base = 65 if ch.isupper() else 97
            x, s = ord(ch) - base, k[i % len(k)]
            if variant == "beaufort":
                y = (s - x) % 26
            elif (variant == "vigenere") == decrypt:
                y = (x - s) % 26
            else:
                y = (x + s) % 26
            out.append(chr(base + y))
            i += 1
        else:
            out.append(ch)
            if advance == "all" or (advance == "punct" and ch != " "):
                i += 1
    return "".join(out)


def main():
    print("1. verification")
    for ct, key in ((C2, "HA"), (C1, "FANONSWAPSANS")):
        pt = crypt(ct, key)
        back = crypt(pt, key, decrypt=False)
        print(f"   {ct!r:30} key {key:14} -> {pt!r}   re-encrypts: {back == ct}")

    print("\n2. pt'z vs it's: shifts per letter")
    for c, p in zip("ptztpmltvdpe", "itstimetodie"):
        print(f"   {c}-{p} = {chr(65 + (ord(c) - ord(p)) % 26)}", end="")
    print()

    print("\n3. crib 'the' under 'lhr'")
    print("   key letters:", "".join(chr(65 + (ord(c) - ord(p)) % 26) for c, p in zip("lhr", "the")))
    print("   FANONSWAPSANS letter positions 9-11 (0-based):", "FANONSWAPSANS"[9:12])
    for adv in ("punct", "all"):
        print(f"   same key, key also advancing on {adv:5}: {crypt(C1, 'FANONSWAPSANS', advance=adv)!r}")

    wl = sys.argv[1] if len(sys.argv) > 1 else os.path.join(
        HERE, "..", "(unresolved)", "mlh-cipher", "work", "data_en", "en_50k.txt")
    if not os.path.exists(wl):
        print("\n(no word list; skipping step 4)")
        return
    freq = {}
    for line in open(wl, encoding="utf-8"):
        w, c = line.split()
        if w.isascii() and w.isalpha():
            freq[w] = freq.get(w, 0) + int(c)
    theme = ("sans papyrus frisk chara asgore toriel undyne alphys gaster flowey flowery dust "
             "dusttale lv exp hp undertale murder kill killed determination soul genocide "
             "snowdin waterfall grillby bones sus among amongus rng fell swap crossbones")
    for w in theme.split():
        freq[w] = max(freq.get(w, 0), 2_000_000)
    tot = sum(freq.values())
    lp = {w: math.log(c / tot) for w, c in freq.items()}

    def score(pt):
        return sum(lp.get(t, -12 - 3 * len(t)) for t in re.findall("[a-z]+", pt))

    keys = {w for w in freq if len(w) >= 2} | set(theme.split())
    words = re.findall("[a-z]+", open(os.path.join(HERE, "work", "unused_content.wikitext")).read().lower())
    for n in range(1, 6):
        for i in range(len(words) - n + 1):
            k = "".join(words[i:i + n])
            if 2 <= len(k) <= 40:
                keys.add(k)
    res = []
    for k in keys:
        for var in ("vigenere", "beaufort", "variant"):
            for adv in ("letters", "punct", "all"):
                res.append((score(crypt(C1, k, variant=var, advance=adv)), k, var, adv))
    res.sort(reverse=True)
    print(f"\n4. {len(keys)} keys x 9 settings = {len(res)} trials; best scores:")
    shown = 0
    for s, k, var, adv in res:
        tag = "  <- FANONSWAPSANS family" if k.startswith("fanonswapsans") else ""
        if tag and k != "fanonswapsans":
            continue
        print(f"   {s:7.1f}  {k:22} {var:9} {adv}{tag}")
        shown += 1
        if shown >= 10:
            break


if __name__ == "__main__":
    main()
