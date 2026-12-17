"""Solve the header line of "Oculus qui sapientiam quaesivit".

The header (typed in Wingdings) reads orsam://kgrniyb.fr/phydm4wec. The Latin verses
below it say: a Roman leader (Caesar) shifted it by a number from the dreamer's
(Mendeleev's) table, Bellaso's cipher (the "Vigenere") distorted it with "my name",
and the reader must invert both. This script
  1. assumes only the shape <scheme>://<domain>.<tld>/<code> and the crib https://discord.gg/,
  2. finds the per-letter shifts and the shortest period they fit,
  3. lists the key for every possible Caesar constant (shifts = key + constant),
  4. shows the one where key and constant name the same element (ARSEN, Z = 33),
  5. decrypts and re-encrypts. Writes results/solution.txt.
"""
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CT = "orsam://kgrniyb.fr/phydm4wec"
CRIB = "https://discord.gg/"

A = "abcdefghijklmnopqrstuvwxyz"


def letters(s):
    return [c for c in s if c.isalpha()]


def shift_letter(c, k):
    if not c.isalpha():
        return c
    base = ord("A") if c.isupper() else ord("a")
    return chr(base + (ord(c) - base + k) % 26)


def encrypt(pt, key="ARSEN", caesar=33):
    """Caesar by `caesar`, then Bellaso/Vigenere with `key`; letters only, key advances on letters."""
    out, i = [], 0
    for c in pt:
        if c.isalpha():
            c = shift_letter(c, caesar)
            c = shift_letter(c, ord(key[i % len(key)].upper()) - 65)
            i += 1
        out.append(c)
    return "".join(out)


def decrypt(ct, key="ARSEN", caesar=33):
    """Invert their actions: undo the Vigenere, then undo the Caesar."""
    out, i = [], 0
    for c in ct:
        if c.isalpha():
            c = shift_letter(c, -(ord(key[i % len(key)].upper()) - 65))
            c = shift_letter(c, -caesar)
            i += 1
        out.append(c)
    return "".join(out)


def main():
    out = []
    p = out.append
    p(f"ciphertext   {CT}")
    p(f"crib         {CRIB}   (scheme://domain.tld/ pattern: 5 letters, 7 letters, 2 letters)")
    c_l, p_l = letters(CT), letters(CRIB)
    sh = [(A.index(c) - A.index(q)) % 26 for c, q in zip(c_l, p_l)]
    p("")
    p("letter  " + " ".join(f"{c}" .rjust(2) for c in c_l[:len(p_l)]))
    p("crib    " + " ".join(f"{c}".rjust(2) for c in p_l))
    p("shift   " + " ".join(f"{s:2d}" for s in sh))
    for per in range(1, len(sh) + 1):
        if all(sh[i] == sh[i % per] for i in range(len(sh))):
            break
    p(f"shortest period fitting all {len(sh)} crib letters: {per}   (shifts {sh[:per]})")
    # does a key that also steps over ':', '/', '.' fit?  (it does not)
    allpos = [(i, (A.index(CT[i]) - A.index(CRIB[i])) % 26) for i in range(len(CRIB)) if CRIB[i].isalpha()]
    fits = []
    for q in range(1, 19):
        seen = {}
        good = True
        for i, s in allpos:
            if seen.setdefault(i % q, s) != s:
                good = False
                break
        if good:
            fits.append(q)
    p(f"if the key also stepped on punctuation, periods that would fit: {fits[:6]} (none short; letters-only stepping is the scheme)")
    p("")
    p("shifts = key letter + Caesar constant N.  Key for each N (mod 26):")
    for n in range(26):
        key = "".join(A[(s - n) % 26].upper() for s in sh[:per])
        mark = ""
        if key == "ARSEN":
            mark = "  <- ARSEN = arsenic (German/Russian/Polish name); arsenic's atomic number 33 = 26 + 7"
        p(f"  N={n:2d}  {key}{mark}")
    p("")
    pt = decrypt(CT)
    p(f"decrypt (key ARSEN, Caesar 33):  {pt}")
    p(f"re-encrypt check:                {encrypt(pt)}  {'MATCH' if encrypt(pt) == CT else 'MISMATCH'}")
    p("")
    p("Undoing the Caesar with N = 3 (Caesar's own shift, or copper Z = 29 = 26 + 3) instead gives key "
      + "".join(A[(s - 3) % 26].upper() for s in sh[:per]) + ": not a word.")
    text = "\n".join(out)
    print(text)
    os.makedirs(os.path.join(ROOT, "results"), exist_ok=True)
    open(os.path.join(ROOT, "results/solution.txt"), "w").write(text + "\n")


if __name__ == "__main__":
    main()
