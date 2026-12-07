#!/usr/bin/env python3
"""Decode the Striking_Rhubarb_866 cipher, re-encode the plaintext, and
(optionally) run the pattern check on word 8.

    python3 verify.py                 # decode + re-encode
    python3 verify.py count_1w.txt    # also: which top-100k words fit word 8?
"""
import sys
from collections import defaultdict

CT = "428011122 02 4251027 44272822 8121 3242511115 41181 53118602114160246231122"
ORDER = "opqrsthijklmnuvwxyzabcdefg"            # number n -> ORDER[n-1]
NUM = {c: i + 1 for i, c in enumerate(ORDER)}
PLAIN = "congratulations you solved my cipher have a cookie"


def splits(s):
    """All ways to cut a digit string into numbers 1..26 (no leading zeros)."""
    if not s:
        yield ()
        return
    for L in (1, 2):
        if L <= len(s) and s[0] != "0" and 1 <= int(s[:L]) <= 26:
            for rest in splits(s[L:]):
                yield (int(s[:L]),) + rest


def encode(text):
    msg = " ".join("".join(str(NUM[c]) for c in w) for w in text.split())
    return msg[::-1]                                  # reverse the whole message


def decode_all(ct):
    """Every reading of every word (whole message reversed first)."""
    return [["".join(ORDER[n - 1] for n in sp) for sp in splits(w)]
            for w in ct[::-1].split()]


if __name__ == "__main__":
    for i, readings in enumerate(decode_all(CT), 1):
        print(f"plaintext word {i}: {len(readings)} splits -> {readings[:6]}{' ...' if len(readings) > 6 else ''}")
    print("re-encoded:", encode(PLAIN))
    print("matches posted ciphertext:", encode(PLAIN) == CT)

    if len(sys.argv) > 1:
        def pat(seq):
            m = {}
            return tuple(m.setdefault(x, len(m)) for x in seq)
        bypat = defaultdict(list)
        for line in list(open(sys.argv[1]))[:100000]:
            w = line.split("\t")[0]
            if w.isalpha():
                bypat[pat(w)].append(w)
        w8 = CT.split()[-1][::-1]
        hits = [(w, sp) for sp in splits(w8) for w in bypat.get(pat(sp), [])]
        print(f"word 8 read backwards = {w8}: {len(list(splits(w8)))} splits, "
              f"top-100k words fitting a split pattern: {hits}")
