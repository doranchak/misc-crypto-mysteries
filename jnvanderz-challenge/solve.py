#!/usr/bin/env python3
"""
u/jnvanderz "Easy challenge" (r/ciphers) -- SOLVED.

The ciphertext is Base64 using a custom alphabet: 0-9 A-Z a-z + /
(digits first) instead of the RFC 4648 order A-Z a-z 0-9 + /.

Usage: python3 solve.py
"""
import itertools
import string

CT = "I6zt86HfP21vRtKWQsvlTo1987TXSo1rSsbkPo1X86DrStHlRI1ZQ65oOMDqPN8WSsLq86PlSY1qQ6bp849XSsKsD21jPNDpOMTbFm"

GROUPS = {
    "digits": string.digits,
    "upper": string.ascii_uppercase,
    "lower": string.ascii_lowercase,
    "+/": "+/",
}


def decode(ct, alphabet):
    """Base64 decode with an arbitrary 64-char alphabet (unpadded). Returns (bytes, leftover_bits)."""
    bits = "".join(format(alphabet.index(c), "06b") for c in ct)
    n = len(bits) // 8
    data = bytes(int(bits[i * 8:(i + 1) * 8], 2) for i in range(n))
    return data, bits[n * 8:]


def printable_ratio(data):
    return sum(32 <= b < 127 for b in data) / len(data)


def main():
    print("length:", len(CT), "chars ->", len(CT) * 6 // 8, "bytes +", len(CT) * 6 % 8, "spare bits")
    print("distinct symbols:", len(set(CT)))
    for p in (4,):
        print(f"\nposition structure, period {p}:")
        for c in range(p):
            print(" col", c, "".join(sorted(set(CT[c::p]))))
    print("\npositions of '1':", [i for i, c in enumerate(CT) if c == "1"],
          "-> all mod 4 =", {i % 4 for i, c in enumerate(CT) if c == "1"})

    print("\nsearching all 24 orderings of the four alphabet groups:")
    results = []
    for perm in itertools.permutations(GROUPS):
        alpha = "".join(GROUPS[g] for g in perm)
        data, left = decode(CT, alpha)
        results.append((printable_ratio(data), perm, alpha, data, left))
    results.sort(key=lambda r: -r[0])
    for ratio, perm, alpha, data, left in results[:5]:
        print(f"  {ratio:5.1%}  {' < '.join(perm):28s} {data[:40]!r}")

    ratio, perm, alpha, data, left = results[0]
    print("\nBEST alphabet:", alpha)
    print("leftover bits:", repr(left), "(zero padding)" if set(left) <= {"0"} else "")
    print("PLAINTEXT:", data.decode())


if __name__ == "__main__":
    main()
