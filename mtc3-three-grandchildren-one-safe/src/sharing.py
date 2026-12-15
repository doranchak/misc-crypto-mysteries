"""Split a secret among several heirs so that any THRESHOLD of them can recover it.

Written for Margarete Haller by her nephew. Python handles integers of any size,
so the polynomial is evaluated over the whole numbers. Nothing has to be reduced
modulo anything, and nothing can overflow.
"""

import secrets
from fractions import Fraction

THRESHOLD = 4


def text_to_number(text: str) -> int:
    return int.from_bytes(text.encode("utf-8"), "big")


def number_to_text(number: int) -> str:
    return number.to_bytes((number.bit_length() + 7) // 8, "big").decode("utf-8")


def split(secret: str, tax_ids: dict[str, int]) -> dict[str, tuple[int, int]]:
    """Give every heir the point (tax ID, f(tax ID)) of a random polynomial f with f(0) = secret."""
    coefficients = [text_to_number(secret)]
    coefficients += [secrets.randbits(128) for _ in range(THRESHOLD - 1)]

    shares = {}
    for name, x in tax_ids.items():
        y = sum(c * x**i for i, c in enumerate(coefficients))
        shares[name] = (x, y)
    return shares


def combine(points: list[tuple[int, int]]) -> int:
    """Evaluate the interpolating polynomial through the given points at 0 (Lagrange)."""
    if len(points) < THRESHOLD:
        raise ValueError(f"at least {THRESHOLD} shares are needed")

    total = Fraction(0)
    for j, (xj, yj) in enumerate(points):
        term = Fraction(yj)
        for m, (xm, _) in enumerate(points):
            if m != j:
                term *= Fraction(-xm, xj - xm)
        total += term
    return int(total)


if __name__ == "__main__":
    # Demo with made-up tax IDs. Four shares give the secret back, three do not.
    demo = split("TEST", {"A": 12345678901, "B": 23456789012, "C": 34567890123,
                          "D": 45678901234, "E": 56789012345})
    points = list(demo.values())
    print("four shares:", number_to_text(combine(points[:4])))
    try:
        combine(points[:3])
    except ValueError as error:
        print("three shares:", error)
