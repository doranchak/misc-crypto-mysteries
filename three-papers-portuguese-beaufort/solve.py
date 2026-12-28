#!/usr/bin/env python3
"""Solve the r/ciphers 1yvpn6u "Minha irmã recebeu esse enigma" note (three papers).

Stdlib only.  Usage:
    python3 solve.py                      # verify the solution, Kasiski table, key tables
    python3 solve.py --wordlist pt.txt    # also rerun the crib search (periods 1-13)

The crib search needs a Portuguese word-frequency list, one "word count" per line,
e.g. hermitdave/FrequencyWords content/2018/pt_br/pt_br_50k.txt:
    https://raw.githubusercontent.com/hermitdave/FrequencyWords/master/content/2018/pt_br/pt_br_50k.txt
Several --wordlist arguments may be given.  Results go to results/.
"""
import argparse, json, os, unicodedata
from collections import defaultdict

A = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
PAPERS = ["QZ BUCDUCOC", "MSUCSPJM Q", "ROPAY KH"]   # paper 2, 7th glyph read as J
WILD = 16            # index (0-based, letters only) of the uncertain paper-2 glyph
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "results")

def letters(s): return "".join(c for c in s if c in A)
def num(c): return A.index(c)

CT = letters("".join(PAPERS))                     # 26 letters, papers kept in order
WORD_BOUNDS = []                                  # (start, end) of each written word
_p = 0
for w in " ".join(PAPERS).split():
    WORD_BOUNDS.append((_p, _p + len(w))); _p += len(w)

def beaufort(text, key):
    """C = K - P and P = K - C (self-reciprocal). Non-letters kept, key skips them."""
    out, i = [], 0
    for c in text:
        if c in A:
            out.append(A[(num(key[i % len(key)]) - num(c)) % 26]); i += 1
        else:
            out.append(c)
    return "".join(out)

def atbash_minus(text, shifts):
    """The same cipher written the way the note's hint suggests:
    number the letters A=0..Z=25, Atbash (n -> 25-n), then subtract the repeating shifts."""
    out, i = [], 0
    for c in text:
        if c in A:
            out.append(A[(25 - num(c) - shifts[i % len(shifts)]) % 26]); i += 1
        else:
            out.append(c)
    return "".join(out)

def kasiski():
    lines = ["Repeated letters / bigrams in the 26-letter stream (papers in order, spaces removed)",
             "stream: " + CT, ""]
    pos = defaultdict(list)
    for i, c in enumerate(CT): pos[c].append(i)
    big = defaultdict(list)
    for i in range(len(CT) - 1): big[CT[i:i + 2]].append(i)
    for label, table in (("bigram", big), ("letter", pos)):
        for g, ps in sorted(table.items()):
            if len(ps) < 2: continue
            ds = [b - a for a in ps for b in ps if b > a]
            lines.append(f"{label} {g}: positions {ps}  distances {ds}  "
                         f"mult-of-3 {sum(d % 3 == 0 for d in ds)}/{len(ds)}  "
                         f"mult-of-6 {sum(d % 6 == 0 for d in ds)}/{len(ds)}")
    return "\n".join(lines)

def strip_accents(w):
    return "".join(c for c in unicodedata.normalize("NFD", w)
                   if unicodedata.category(c) != "Mn").upper()

def load_words(paths):
    freq = defaultdict(int)
    for p in paths:
        with open(p, encoding="utf-8") as f:
            for line in f:
                parts = line.split()
                if not parts: continue
                w = strip_accents(parts[0])
                if w.isalpha() and all(c in A for c in w):
                    freq[w] += int(parts[1]) if len(parts) > 1 and parts[1].isdigit() else 1
    return freq

def crib_search(freq, periods=range(1, 14)):
    """Put a dictionary word on each 8-letter word (BUCDUCOC, MSUCSPJM) and keep
    keys that stay consistent for a repeating key of the given period; then check
    whether the four short words also decrypt to dictionary words."""
    w8 = [w for w in freq if len(w) == 8]
    (a0, a1), (b0, b1) = WORD_BOUNDS[1], WORD_BOUNDS[2]
    C = [num(c) for c in CT]
    found = []
    for mode in ("vigenere", "beaufort"):
        shift = (lambda c, p: (c - p) % 26) if mode == "vigenere" else (lambda c, p: (c + p) % 26)
        dec = (lambda c, k: (c - k) % 26) if mode == "vigenere" else (lambda c, k: (k - c) % 26)
        for per in periods:
            # index the second long word by the letters whose key column the first word fixes
            cols_a = {i % per for i in range(a0, a1)}
            known = [j for j in range(b1 - b0) if (b0 + j) % per in cols_a and b0 + j != WILD]
            for wa in w8:
                key, ok = {}, True
                for j, ch in enumerate(wa):
                    i = a0 + j; s = shift(C[i], num(ch)); r = i % per
                    if key.setdefault(r, s) != s: ok = False; break
                if not ok: continue
                templ = {j: A[dec(C[b0 + j], key[(b0 + j) % per])] for j in known}
                for wb in w8:
                    if any(wb[j] != t for j, t in templ.items()): continue
                    k2, ok = dict(key), True
                    for j, ch in enumerate(wb):
                        i = b0 + j
                        if i == WILD: continue
                        s = shift(C[i], num(ch)); r = i % per
                        if k2.setdefault(r, s) != s: ok = False; break
                    if not ok: continue
                    pt = "".join(A[dec(C[i], k2[i % per])] if i % per in k2 else "?"
                                 for i in range(len(CT)))
                    words = [pt[s:e] for s, e in WORD_BOUNDS]
                    short_ok = sum(words[n] in freq for n in (0, 3, 4, 5))
                    found.append({"mode": mode, "period": per,
                                  "key": "".join(A[k2[r]] if r in k2 else "?" for r in range(per)),
                                  "plaintext": " ".join(words), "short_words_in_dictionary": short_ok})
    found.sort(key=lambda r: (-r["short_words_in_dictionary"], r["period"]))
    return found

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--wordlist", action="append", default=[])
    args = ap.parse_args()
    os.makedirs(OUT, exist_ok=True)

    key = "UTWCCM"
    shifts = [(25 - num(k)) % 26 for k in key]          # 5 6 3 23 23 13
    full = beaufort(" | ".join(PAPERS), key)
    assert full == atbash_minus(" | ".join(PAPERS), shifts)
    stream = letters(full)
    keystream = [(num(c) + num(p)) % 26 for c, p in zip(CT, stream)]
    assert all(keystream[i] == num(key[i % 6]) for i in range(len(CT)))

    kas = kasiski()
    with open(os.path.join(OUT, "kasiski.txt"), "w") as f: f.write(kas + "\n")
    print(kas, "\n")

    rows = []
    for i, (c, p) in enumerate(zip(CT, stream)):
        rows.append({"i": i, "cipher": c, "atbash": A[25 - num(c)], "shift": shifts[i % 6],
                     "beaufort_key": key[i % 6], "plain": p})
    print("Decryption:", full)
    print("Beaufort key:", key, "   Atbash-then-subtract shifts:", shifts)
    print(" i  C  Atbash  -shift  P")
    for r in rows:
        print(f"{r['i']:2d}  {r['cipher']}  {r['atbash']}       {r['shift']:2d}    {r['plain']}")
    sol = {"ciphertext_papers": PAPERS, "plaintext": full,
           "plaintext_readable": "Eu viajaria quarenta e cinco km",
           "english": "I would travel forty-five km",
           "beaufort_key": key, "atbash_then_subtract_shifts": shifts,
           "per_letter": rows}
    with open(os.path.join(OUT, "solution.json"), "w") as f: json.dump(sol, f, indent=1, ensure_ascii=False)

    if args.wordlist:
        freq = load_words(args.wordlist)
        found = crib_search(freq)
        counts = defaultdict(int)
        for r in found:
            counts[(r["mode"], r["period"], r["short_words_in_dictionary"])] += 1
        with open(os.path.join(OUT, "crib_search.txt"), "w") as f:
            f.write(f"Crib search, periods 1-13, Vigenere and Beaufort, {len(freq)} dictionary words, "
                    f"paper-2 glyph {WILD} left open.\nConsistent (word, word, key) triples: {len(found)}\n\n"
                    "Counts by mode, period, and how many of the 4 short words (QZ, Q, ROPAY, KH) "
                    "also decrypt to dictionary words:\n")
            for k in sorted(counts):
                f.write(f"  {k[0]:9s} period {k[1]:2d}  short words {k[2]}/4: {counts[k]}\n")
            f.write("\nEvery candidate with period <= 10, and every candidate with 4/4 short words "
                    "(longer periods have too few constraints and give word salad):\n")
            for r in found:
                if r["period"] <= 10 or r["short_words_in_dictionary"] == 4:
                    f.write(json.dumps(r, ensure_ascii=False) + "\n")
        print(f"\nCrib search: {len(found)} consistent candidates")
        for r in found[:10]: print(r)

if __name__ == "__main__":
    main()
