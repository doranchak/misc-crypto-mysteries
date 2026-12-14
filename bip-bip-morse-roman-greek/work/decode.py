#!/usr/bin/env python3
"""Decode u/-_Alxia_-'s "I want to test this cipher for a futur game puzzle".

Chain:  逼 (bī, 1st tone, long level)  -> dash
        必 (bì, 4th tone, short fall)  -> dot
        space-separated groups  -> Morse letters (all turn out to be C D I L V X)
        "，" closes a number, "/" closes a word, line breaks are only wrapping
        letters of a number      -> Roman numeral value
        value                    -> Greek alphabetic (Milesian) numeral letter
Run:  python3 -I work/decode.py   (from the folder; reads results/raw/*.json)
"""
import json, os, re, sys, unicodedata
from itertools import combinations
from math import comb

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
RAW = os.path.join(ROOT, "results", "raw")
OUT = os.path.join(ROOT, "results")

MORSE = {
    ".-": "A", "-...": "B", "-.-.": "C", "-..": "D", ".": "E", "..-.": "F",
    "--.": "G", "....": "H", "..": "I", ".---": "J", "-.-": "K", ".-..": "L",
    "--": "M", "-.": "N", "---": "O", ".--.": "P", "--.-": "Q", ".-.": "R",
    "...": "S", "-": "T", "..-": "U", "...-": "V", ".--": "W", "-..-": "X",
    "-.--": "Y", "--..": "Z",
}
ROMAN = {"I": 1, "V": 5, "X": 10, "L": 50, "C": 100, "D": 500, "M": 1000}
GREEK = [  # Milesian / alphabetic Greek numerals (ϛ stigma 6, ϟ koppa 90, ϡ sampi 900)
    ("α", 1), ("β", 2), ("γ", 3), ("δ", 4), ("ε", 5), ("ϛ", 6), ("ζ", 7), ("η", 8), ("θ", 9),
    ("ι", 10), ("κ", 20), ("λ", 30), ("μ", 40), ("ν", 50), ("ξ", 60), ("ο", 70), ("π", 80), ("ϟ", 90),
    ("ρ", 100), ("σ", 200), ("τ", 300), ("υ", 400), ("φ", 500), ("χ", 600), ("ψ", 700), ("ω", 800), ("ϡ", 900),
]
VAL2GR = {v: g for g, v in GREEK}
GR2VAL = {g: v for g, v in GREEK}
GR2VAL["ς"] = 200  # final sigma


def roman_value(s):
    tot = 0
    for i, ch in enumerate(s):
        v = ROMAN[ch]
        if i + 1 < len(s) and ROMAN[s[i + 1]] > v:
            tot -= v
        else:
            tot += v
    return tot


def to_roman(n):
    out = ""
    for v, r in [(1000, "M"), (900, "CM"), (500, "D"), (400, "CD"), (100, "C"), (90, "XC"),
                 (50, "L"), (40, "XL"), (10, "X"), (9, "IX"), (5, "V"), (4, "IV"), (1, "I")]:
        while n >= v:
            out += r
            n -= v
    return out


def load_cipher(pid):
    p = json.load(open(os.path.join(RAW, f"post_{pid}.json")))["data"][0]
    body = p["selftext"].split("Hint 1")[0]
    return p, body


def tokenize(body):
    """Return list of words; word = list of numbers; number = list of 逼必 groups."""
    flat = body.replace("\n", " ")
    words = []
    for wtxt in flat.split("/"):
        nums = []
        for ntxt in wtxt.split("，"):
            groups = ntxt.split()
            if groups:
                nums.append(groups)
        if nums:
            words.append(nums)
    return words


def decode(body, long_char="逼", short_char="必"):
    table = {long_char: "-", short_char: "."}
    words = tokenize(body)
    rows = []
    for wi, w in enumerate(words):
        for ni, num in enumerate(w):
            morse = ["".join(table[c] for c in g) for g in num]
            letters = "".join(MORSE.get(m, "?") for m in morse)
            ok_roman = all(ch in ROMAN for ch in letters)
            val = roman_value(letters) if ok_roman else None
            canon = ok_roman and to_roman(val) == letters
            greek = VAL2GR.get(val, "?") if val else "?"
            rows.append(dict(word=wi, num=ni, groups=num, morse=morse, letters=letters,
                             value=val, canonical=canon, greek=greek))
    return rows


def encode(greek_text, long_char="逼", short_char="必"):
    inv = {v: k for k, v in MORSE.items()}
    t = unicodedata.normalize("NFD", greek_text.lower())
    t = "".join(c for c in t if unicodedata.category(c) != "Mn")
    words = []
    for w in t.split():
        nums = []
        for ch in w:
            if ch not in GR2VAL:
                continue
            r = to_roman(GR2VAL[ch])
            nums.append(" ".join(inv[x].replace("-", long_char).replace(".", short_char) for x in r))
        if nums:
            words.append("， ".join(nums))
    return " / ".join(words)


def norm(s):
    s = s.replace("\n", " ")
    s = re.sub(r"\s*，\s*", "，", s)
    s = re.sub(r"\s*/\s*", "/", s)
    return re.sub(r"\s+", " ", s).strip()


def main():
    p1, b1 = load_cipher("1x9qemk")
    p2, b2 = load_cipher("1yjdb33")
    print("cipher bodies identical after whitespace normalisation:", norm(b1) == norm(b2))
    chars = sorted(set(c for c in b1 if not c.isspace()))
    print("distinct non-space characters:", " ".join(chars))

    rows = decode(b1)
    groups = sorted(set(g for r in rows for g in r["groups"]))
    print("\ndistinct 逼必 groups:", len(groups))
    for g in groups:
        m = "".join("-" if c == "逼" else "." for c in g)
        m2 = "".join("." if c == "逼" else "-" for c in g)
        n = sum(1 for r in rows for x in r["groups"] if x == g)
        print(f"  {g:6s} x{n:2d}  逼=dash: {m:5s} -> {MORSE.get(m,'?')}   (control 逼=dot: {m2:5s} -> {MORSE.get(m2,'(none)')})")

    words = []
    print("\nnumber-by-number:")
    for r in rows:
        print(f"  w{r['word']} n{r['num']:<2d} {' '.join(r['groups']):24s} {' '.join(r['morse']):18s} "
              f"{r['letters']:5s} = {r['value']:>3}  canonical={r['canonical']}  -> {r['greek']}")
    for wi in sorted(set(r["word"] for r in rows)):
        words.append("".join(r["greek"] for r in rows if r["word"] == wi))
    plain = " ".join(words)
    print("\nGreek (no accents):", plain)
    print("with accents      : Τα λουλούδια ανθίζουν την άνοιξη.")
    print("English           : The flowers bloom in (the) spring.")

    # --- controls ---
    print("\nCONTROLS")
    allcanon = all(r["canonical"] for r in rows)
    allgreek = all(r["greek"] != "?" for r in rows)
    print("  every comma-group is a canonical Roman numeral:", allcanon)
    print("  every value is a single Greek numeral letter   :", allgreek)
    rev = decode(b1, long_char="必", short_char="逼")
    rl = "".join(r["letters"] for r in rev)
    print("  reverse mapping (逼=dot) letters, Roman share:",
          f"{sum(c in ROMAN for c in rl)}/{len(rl)}", "unknown codes:", rl.count("?"))
    # chance that the 6 distinct codes (lengths 2,3,4,4,4,4) all hit Roman numerals
    by_len = {}
    for code, L in MORSE.items():
        by_len.setdefault(len(code), []).append(L)
    p = (sum(c in ROMAN for c in by_len[2]) / 4) * (sum(c in ROMAN for c in by_len[3]) / 8) * \
        (comb(sum(c in ROMAN for c in by_len[4]), 4) / comb(16, 4))
    print(f"  P(random dot/dash code set of these lengths is all Roman numerals) = {p:.2e} "
          f"(x2 for either labelling = {2*p:.2e})")

    enc = encode("Τα λουλούδια ανθίζουν την άνοιξη")
    print("\nre-encoding the Greek reproduces the post exactly (modulo spacing):", norm(enc) == norm(b1))

    with open(os.path.join(OUT, "decode_output.json"), "w") as f:
        json.dump(dict(rows=rows, greek=plain, greek_accented="Τα λουλούδια ανθίζουν την άνοιξη.",
                       english="The flowers bloom in (the) spring.", reencode_matches=norm(enc) == norm(b1),
                       p_all_roman=p), f, ensure_ascii=False, indent=1)
    with open(os.path.join(OUT, "plaintext.txt"), "w") as f:
        f.write("Τα λουλούδια ανθίζουν την άνοιξη.\n(ta louloudia anthizoun tin anoixi)\n"
                "The flowers bloom in (the) spring.\n")


if __name__ == "__main__":
    main()
