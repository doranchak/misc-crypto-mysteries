"""Decode the r/codes mjpgeg "coded message" (three exponent sums).

Usage: python3 -I work/decode.py [path/to/count_1w_top50k.txt]
  (word list used: work/count_1w_top50k.txt, top 50k of
   Norvig https://norvig.com/ngrams/count_1w.txt)

Each term b^e is read as "press phone key b, e times" (multi-tap texting).
Each line (problem) is one word.  Also checks OP's arithmetic and prints the
scores of the other readings that were tried.
"""
import sys

# ITU E.161 / standard phone keypad letters
KEYPAD = {2: "ABC", 3: "DEF", 4: "GHI", 5: "JKL", 6: "MNO", 7: "PQRS", 8: "TUV", 9: "WXYZ"}

# transcription from the photo: list of lines, each a list of (base, exponent)
LINES = [
    [(4, 3)],
    [(5, 3), (4, 3), (5, 2), (3, 2)],   # 3rd exponent: written like the other 2s; OP typed 5^8
    [(9, 3), (6, 3), (8, 2)],
]
WRITTEN_ANSWERS = [64, 390823, 1009]     # OP's own answers on the sheet


def multitap(key, presses, wrap=None):
    """Letter after pressing `key` `presses` times.  wrap='letters' cycles through the
    letters only (old Nokia style is letters then the digit; both are shown)."""
    letters = KEYPAD[key]
    if presses <= len(letters):
        return letters[presses - 1]
    if wrap == "letters":
        return letters[(presses - 1) % len(letters)]
    if wrap == "letters+digit":
        cyc = letters + str(key)
        return cyc[(presses - 1) % len(cyc)]
    return "?"


def main():
    print("== OP's arithmetic ==")
    for line, ans in zip(LINES, WRITTEN_ANSWERS):
        s = sum(b ** e for b, e in line)
        print(" + ".join(f"{b}^{e}" for b, e in line), "=", s, "| written:", ans,
              "| match" if s == ans else "| differs")
    alt = 5 ** 3 + 4 ** 3 + 5 ** 8 + 3 ** 2
    print("with the 3rd exponent of line 2 read as 8 (OP's transcript): 5^3+4^3+5^8+3^2 =", alt,
          "| match" if alt == WRITTEN_ANSWERS[1] else "| differs")

    print("\n== multi-tap reading (base = key, exponent = presses) ==")
    words = ["".join(multitap(b, e) for b, e in line) for line in LINES]
    print(" ".join(words))
    print("5 pressed 8 times, cycling J-K-L:", multitap(5, 8, "letters"),
          "| cycling J-K-L-5:", multitap(5, 8, "letters+digit"))

    print("\n== other readings tried (all fail) ==")
    a1 = lambda n: chr(64 + n) if 1 <= n <= 26 else "?"
    print("bases as A1Z26     :", " ".join("".join(a1(b) for b, e in l) for l in LINES))
    print("exponents as A1Z26 :", " ".join("".join(a1(e) for b, e in l) for l in LINES))
    print("base*exp as A1Z26  :", " ".join("".join(a1(b * e) for b, e in l) for l in LINES))
    print("b^e mod 26 (A=1)   :", " ".join("".join(a1((b ** e - 1) % 26 + 1) for b, e in l) for l in LINES))
    print("answers, digit A1Z26:", " ".join("".join(a1(int(d)) for d in str(n)) for n in WRITTEN_ANSWERS))
    print("answers mod 26      :", " ".join(a1((n - 1) % 26 + 1) for n in WRITTEN_ANSWERS))

    # T9 check: key sequences alone, ranked by word frequency (prints ranks only)
    if len(sys.argv) > 1:
        rank = {}
        for i, ln in enumerate(open(sys.argv[1], encoding="utf-8")):
            w = ln.split("\t")[0].strip().upper()
            if w.isalpha() and w not in rank:
                rank[w] = i
        k_of = {c: k for k, s in KEYPAD.items() for c in s}
        print("\n== T9 check: the key digits alone (exponents ignored) ==")
        for line, word in zip(LINES, words):
            seq = "".join(str(b) for b, e in line)
            cands = sorted((r, w) for w, r in rank.items()
                           if len(w) == len(seq) and all(k_of.get(c) == int(d) for c, d in zip(w, seq)))
            pos = [w for r, w in cands].index(word) + 1 if word in [w for r, w in cands] else None
            print(f"keys {seq}: {len(cands)} dictionary words; decoded word {word} is #{pos} by frequency")


if __name__ == "__main__":
    main()
