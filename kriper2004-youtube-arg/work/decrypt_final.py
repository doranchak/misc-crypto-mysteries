#!/usr/bin/env python3
"""Decrypt the kriper2004 "конец" (mPEs-TdmdQk) RSA-OAEP block GIVEN the full factorisation of n.

The modulus n in that video is NOT a real RSA semiprime: it is a product of several primes
(3^2 . 23251 . 68819489 . 30579195466843 . <more>), so once every prime factor is known the
private exponent can be reconstructed and the ciphertext decrypted -- no private key needed.

Usage:
    python3 decrypt_final.py factors.txt
  where factors.txt lists every PRIME factor of n, one per line, with optional "^k" for a
  repeated prime (e.g. "3^2"). The script verifies the product equals n, builds the private
  key, RSA-decrypts, and strips OAEP (MGF1-SHA256, empty label) to print the UTF-8 plaintext.

This is standalone (only hashlib + Python big ints); it does not need pycryptodome because
standard RSA objects assume n = p*q and cannot represent a multi-prime modulus like this one.
"""
import sys, hashlib, base64
from math import gcd

# ---- public material transcribed from the video (n re-parsed from the PEM with openssl) ----
N_HEX = ("a202adab54b18f3db7ee00deaa4c88a5629e39ad6ce84595c0f581bd8644a539"
         "6b1bc0ba3df054280fb44b3512c4390b44b32a387442ca70cbb1c98a435049c0"
         "6a1247b20efa0e68406fa4a0227d3ddf62c55a0c6e954f4e5ec69a15d554f9d9"
         "6fafebdae0d217aa58f2ac8e8b4443657402bb3048374a3b1844d65d9df3f07f")
N = int(N_HEX, 16)
E = 65537
CT_B64 = ("CiDCtRTJlqBj7ambkFrznmadXloFrzeCJxffEM7F5/TEzIFOkaMbM1Wazc6Hp46c"
          "Ov3aZNzU/R4T0QNzGjlSlqD+n4q2Yvl9CGJ1/jOk+w83pNpLjRjVu+byRM7m9kb5"
          "L9g2wx5aQxCQyNHSoFX9mxHWGJC1dkKTyh5AqiqG+ek=")
HLEN = 32  # SHA-256


def lcm(a, b):
    return a // gcd(a, b) * b


def i2osp(x, length):
    return x.to_bytes(length, "big")


def os2ip(b):
    return int.from_bytes(b, "big")


def mgf1(seed, length, hfun=hashlib.sha256):
    out = b""
    counter = 0
    while len(out) < length:
        out += hfun(seed + i2osp(counter, 4)).digest()
        counter += 1
    return out[:length]


def oaep_unpad(em, k, label=b""):
    """RFC 8017 RSAES-OAEP decoding; em is the k-byte encoded message. Returns message or None."""
    if len(em) != k or k < 2 * HLEN + 2:
        return None
    y, maskedSeed, maskedDB = em[0], em[1:1 + HLEN], em[1 + HLEN:]
    lhash = hashlib.sha256(label).digest()
    seedMask = mgf1(maskedDB, HLEN)
    seed = bytes(a ^ b for a, b in zip(maskedSeed, seedMask))
    dbMask = mgf1(seed, k - HLEN - 1)
    db = bytes(a ^ b for a, b in zip(maskedDB, dbMask))
    if y != 0:
        return None
    if db[:HLEN] != lhash:
        return None
    i = HLEN
    while i < len(db) and db[i] == 0:
        i += 1
    if i == len(db) or db[i] != 1:
        return None
    return db[i + 1:]


def parse_factors(path):
    facs = {}
    for line in open(path):
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        if "^" in line:
            p, k = line.split("^")
            facs[int(p)] = facs.get(int(p), 0) + int(k)
        else:
            facs[int(line)] = facs.get(int(line), 0) + 1
    return facs


def decrypt_with_factors(facs):
    # verify product
    prod = 1
    for p, k in facs.items():
        prod *= p ** k
    assert prod == N, "product of factors != n (factorisation incomplete or wrong)"
    # lambda(n) = lcm over prime powers of lambda(p^k) = p^(k-1)*(p-1)
    lam = 1
    for p, k in facs.items():
        lam = lcm(lam, p ** (k - 1) * (p - 1))
    assert gcd(E, lam) == 1, "e not invertible mod lambda(n); needs e-th root handling"
    d = pow(E, -1, lam)
    c = os2ip(base64.b64decode(CT_B64))
    k = (N.bit_length() + 7) // 8

    # Standard path: m = c^d mod n recovers the padded message when c is a unit mod every
    # prime power. The only non-unit risk is the 3^2 part (map x->x^e is not bijective on
    # multiples of 3 mod 9); if c == 0 mod 9 we try the three residues {0,3,6} mod 9.
    candidates = []
    base = pow(c, d, N)
    candidates.append(base)
    if N % 9 == 0 and c % 9 == 0:
        n9 = N // 9
        inv = pow(n9 % 9, -1, 9)
        for r in (0, 3, 6):
            # CRT: x ≡ base (mod n9-part) via base already correct there; adjust mod 9 to r
            # Reconstruct x with x ≡ base (mod n/9) and x ≡ r (mod 9)
            x = base % (N // 9)
            # find t so that x + t*(N//9) ≡ r (mod 9)
            t = ((r - x) * inv) % 9
            candidates.append((x + t * (N // 9)) % N)

    for m in candidates:
        em = i2osp(m, k)
        msg = oaep_unpad(em, k)
        if msg is not None:
            try:
                return msg.decode("utf-8")
            except UnicodeDecodeError:
                return repr(msg)
    return None


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print(__doc__)
        print("n bits:", N.bit_length(), " e:", E)
        sys.exit(0)
    facs = parse_factors(sys.argv[1])
    out = decrypt_with_factors(facs)
    if out is None:
        print("OAEP check failed for all candidates (wrong/incomplete factors, or e-th root needed).")
    else:
        print("PLAINTEXT:")
        print(out)
