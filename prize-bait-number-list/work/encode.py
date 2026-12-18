#!/usr/bin/env python3
"""Encoder that reproduces the post's numbers (inferred scheme).

Usage:  python3 -I work/encode.py "some text"

For rows beyond 24 the key r_i = 48 + 24*(i mod 2) - i is extrapolated: the
post only shows i = 0..23, so longer messages are a guess at what the author's
program would print.  Characters must be ASCII 32..126.
"""
import sys

B = 1904628418159341938826


def encode(msg):
    out = []
    for i, ch in enumerate(msg[::-1]):
        o = ord(ch)
        if not 32 <= o <= 126:
            raise ValueError(f"not printable ASCII: {ch!r}")
        r = 48 + 24 * (i % 2) - i
        V = 4096 * (255 - o) - 1365 * r
        out.append(B + 3 * int(bin(V)[2:]))
    return out


def decode(numbers):
    chars = []
    for n in numbers:
        M = str((int(n) - B) // 3)
        if (int(n) - B) % 3 or set(M) - {'0', '1'}:
            raise ValueError(f"{n} is not B + 3 x (0/1 digits)")
        chars.append(chr(255 - int(M, 2) % 1365))
    return ''.join(chars)[::-1]


if __name__ == '__main__':
    msg = sys.argv[1] if len(sys.argv) > 1 else "hello world"
    nums = encode(msg)
    print(' '.join(map(str, nums)))
    assert decode(nums) == msg
