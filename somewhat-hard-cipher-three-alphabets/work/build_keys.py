"""Derive the three per-line keys from the aligned cipher/plain text, check that
each line is one consistent simple substitution, and write results/keys.json.

Run:  /opt/homebrew/bin/python3.11 -I work/build_keys.py   (from the report folder)
"""
import json, os

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
A = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"

# as posted (curly apostrophes U+2019 replaced by ')
CIPHER = [
    "D JBOM D'FM LBW'E DE NDQJE R",
    "CT C HZDGB'S SHGB CS'W TZCY GBAXMH F",
    "TQWC JQY CVAQJCU OTC SLWTCK",
]
# the reading; '#' = the lone final letter the author says means the same thing
# on lines 1 and 2 (not a word; most likely a full stop)
PLAIN = [
    "I HOPE I'VE DON'T IT RIGHT #",
    "IF I HAVEN'T THEN IT'S FAIR ENOUGH #",
    "HOPE YOU ENJOYED THE CIPHER",
]


def main():
    out = []
    for n, (c, p) in enumerate(zip(CIPHER, PLAIN), 1):
        assert len(c) == len(p), (n, len(c), len(p))
        c2p, p2c = {}, {}
        for a, b in zip(c, p):
            if a in " '" or b in " '":
                assert a == b, (n, a, b)
                continue
            if b == "#":
                continue
            assert c2p.setdefault(a, b) == b, f"line {n}: {a} -> {c2p[a]} and {b}"
            assert p2c.setdefault(b, a) == a, f"line {n}: {b} <- {p2c[b]} and {a}"
        dec = "".join(c2p.get(ch, ch) if ch in A else ch for ch in c)
        enc = "".join(p2c.get(ch, ch) if ch in A else ch for ch in p)
        print(f"line {n}: {len(c2p)} letter pairs, consistent; decrypts to {dec}")
        print(f"         re-encrypts to {enc}")
        out.append({
            "line": n, "cipher": c, "plain": p,
            "cipher_to_plain": dict(sorted(c2p.items())),
            "plain_to_cipher": dict(sorted(p2c.items())),
            "plain_row": "".join(p2c.get(x, ".") for x in A),
            "cipher_row": "".join(c2p.get(x, ".") for x in A),
        })
        print("         plain  A-Z ->", out[-1]["plain_row"])
        print("         cipher A-Z ->", out[-1]["cipher_row"])
    with open(os.path.join(ROOT, "results", "keys.json"), "w") as f:
        json.dump(out, f, indent=1)


if __name__ == "__main__":
    main()
