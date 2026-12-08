"""ZodiacFinders.com 'Codes and Ciphers' (27 Jul 2013): key, crib derivation, parse counts.

The public transcription masks six tokens: the man's name, house number, street
name and ZIP. If the unredacted ciphertext is present in the git-ignored
private/ folder, the script also checks the full decryption against it. It
prints only pass/fail and counts for the masked tokens, never their text.

Run from the repo root:
    /opt/homebrew/bin/python3.11 zodiacfinders-blog-cipher/work/solve.py
"""
import json
import math
import os
import string
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
REPORT = os.path.dirname(HERE)
ROOT = os.path.dirname(REPORT)
PRIV = os.path.join(ROOT, "private", "zodiacfinders-blog-cipher")

MASKED = open(os.path.join(REPORT, "transcription.txt")).read().split("\n")[0].strip()
MASK_IDX = [3, 4, 8, 9, 10, 14]          # token positions hidden in the public copy


# ---------------------------------------------------------------- the key
def build_key():
    """Alphabet in pairs, fanned out from the middle of 1..26:
    AB go left from 13 (A=13, B=12), CD go right from 14 (C=14, D=15),
    EF left (11, 10), GH right (16, 17), ... YZ: Y takes the last left slot (1),
    and Z is left with 26, the only free number (Z never occurs)."""
    key, lo, hi = {}, 13, 14
    L = string.ascii_uppercase
    for i in range(0, 24, 2):
        for ch in L[i:i + 2]:
            if (i // 2) % 2 == 0:
                key[ch] = lo
                lo -= 1
            else:
                key[ch] = hi
                hi += 1
    key["Y"] = lo          # 1
    key["Z"] = hi          # 26 (inferred)
    return key


KEY = build_key()
INV = {v: k for k, v in KEY.items()}
assert sorted(KEY.values()) == list(range(1, 27))


# ---------------------------------------------------------- decoding helpers
def parses(digits, pre=()):
    """All ways to cut a digit run into numbers 1..26 (no leading zero)."""
    if not digits:
        yield pre
        return
    for n in (1, 2):
        s = digits[:n]
        if len(s) == n and s[0] != "0" and 1 <= int(s) <= 26:
            yield from parses(digits[n:], pre + (int(s),))


def split_tok(tok):
    core = tok.rstrip(".,")
    return core, tok[len(core):]


def is_number_token(core):
    """Tokens mixing letters and digits are numerals (house number, ZIP)."""
    return any(c.isalpha() for c in core)


def decode_number_token(core):
    """Digit d was written as the letter whose code is d; zero as 20 (= O)."""
    out, i = "", 0
    while i < len(core):
        if core[i].isalpha():
            out += str(KEY[core[i]])
            i += 1
        elif core.startswith("20", i):
            out += "0"
            i += 2
        else:
            raise ValueError(core)
    return out


WORDS = set()
for path in ("/usr/share/dict/words",):
    if os.path.exists(path):
        WORDS |= {w.strip().upper() for w in open(path) if w.strip().isalpha()}
WORDS |= {"CT", "GA"}


def bigram_model():
    c = Counter()
    for w in WORDS:
        s = "^" + w + "$"
        c.update(s[i:i + 2] for i in range(len(s) - 1))
    tot = Counter()
    for bg, n in c.items():
        tot[bg[0]] += n
    lp = {}
    for a in "^" + string.ascii_uppercase:
        for b in string.ascii_uppercase + "$":
            lp[a + b] = math.log((c[a + b] + 0.5) / (tot[a] + 0.5 * 27))
    return lp


LP = bigram_model()


def score(word):
    s = "^" + word + "$"
    return sum(LP[s[i:i + 2]] for i in range(len(s) - 1)) / (len(word) + 1)


def readings(digits):
    """Every parse of a digit run, as letters, ranked: dictionary words first, then bigram score."""
    out = []
    for p in parses(digits):
        w = "".join(INV[n] for n in p)
        out.append((w in WORDS, score(w), w, p))
    out.sort(key=lambda t: (not t[0], -t[1]))
    return out


# ---------------------------------------------------------------- analysis
def main():
    res = {}
    toks = MASKED.split()
    res["key_plain_to_number"] = {k: KEY[k] for k in string.ascii_uppercase}
    print("KEY  " + "  ".join(f"{k}={KEY[k]}" for k in string.ascii_uppercase))
    print("     number order: " + " ".join(f"{n}{INV[n]}" for n in range(1, 27)))

    # 1. crib from the post's own text ("you will know his full name and address")
    crib = [("17922", "HIS"), ("613711", "NAME"), ("922", "IS")]
    print("\n1. Crib HIS NAME IS on the first three tokens")
    assign = {}
    for ct, pt in crib:
        fits = [p for p in parses(ct) if len(p) == len(pt)]
        assert len(fits) == 1, (ct, fits)
        for ch, n in zip(pt, fits[0]):
            assert assign.get(ch, n) == n, "inconsistent crib"
            assign[ch] = n
        print(f"   {ct:>8} -> {'-'.join(map(str, fits[0])):<12} = {pt}  (only parse of that length)")
    print("   letters fixed:", " ".join(f"{k}={v}" for k, v in sorted(assign.items())))
    res["crib_assignments"] = assign
    # predictions for later tokens using only those 7 letters
    inv7 = {v: k for k, v in assign.items()}
    print("   predictions for later tokens from those 7 letters alone:")
    for t in ("1711", "1323", "19921122"):
        best = []
        for p in parses(t):
            w = "".join(inv7.get(n, "?") for n in p)
            best.append((w.count("?"), w, p))
        best.sort()
        print(f"   {t:>9} -> {best[0][1]}   ({'-'.join(map(str, best[0][2]))})")

    # 2. segmentation counts and the readings under the full key
    print("\n2. Parses per token (numbers 1..26) and the reading under the key")
    total = 1
    rows = []
    full = None
    pfile = os.path.join(PRIV, "ciphertext-full.txt")
    if os.path.exists(pfile):
        full = open(pfile).read().split()
        assert len(full) == len(toks)
        for i, (a, b) in enumerate(zip(full, toks)):
            assert (a == b) == (i not in MASK_IDX), i
    for i, tok in enumerate(full or toks):
        core, tail = split_tok(tok)
        masked = i in MASK_IDX
        if is_number_token(core):
            n_parse, reading, rank, in_dict = 1, decode_number_token(core), 1, None
        else:
            r = readings(core)
            n_parse, reading, in_dict = len(r), r[0][2], r[0][0]
            rank = 1
            n_dict = sum(1 for x in r if x[0])
        total *= n_parse
        row = {"i": i, "token": "[masked]" if masked else tok, "parses": n_parse}
        if not masked:
            row["reading"] = reading + tail
            if not is_number_token(core):
                row["dictionary_parses"] = n_dict
        else:
            row["dictionary_parses"] = None if is_number_token(core) else n_dict
        rows.append(row)
        shown = "[masked]" if masked else reading + tail
        extra = "" if is_number_token(core) else f"  dictionary words among parses: {n_dict}"
        print(f"   {('[masked]' if masked else tok):>18}  parses={n_parse:<4} top={shown}{extra}")
    print(f"   whole message: {total:,} segmentations")
    res["tokens"] = rows
    res["total_segmentations"] = total

    # 3. full verification against the private plaintext (no text printed)
    pt_file = os.path.join(PRIV, "plaintext-full.txt")
    if full and os.path.exists(pt_file):
        want = open(pt_file).read().split()
        got = []
        for tok in full:
            core, tail = split_tok(tok)
            if is_number_token(core):
                got.append(decode_number_token(core) + tail)
            else:
                got.append(readings(core)[0][2] + tail)
        ok = got == want
        mism = [i for i, (a, b) in enumerate(zip(got, want)) if a != b]
        print(f"\n3. Full decryption (top-ranked parse of every token) equals the private plaintext: {ok}"
              + ("" if ok else f"  mismatched token positions: {mism}"))
        # does the ranker's top parse match without any help, token by token?
        res["full_verified"] = ok
        res["top_parse_mismatch_positions"] = mism
        # letters attested anywhere in the message
        letters = sorted(set("".join(w.strip(".,") for w in want if not w.strip(".,").isdigit())))
        res["letters_attested"] = "".join(letters)
        print("   letters attested in the message:", "".join(letters))
    else:
        print("\n3. private plaintext not present: skipped full check")

    with open(os.path.join(REPORT, "results", "solve.json"), "w") as f:
        json.dump(res, f, indent=1)
    print("\nwrote results/solve.json")


if __name__ == "__main__":
    main()
