"""Solve the Z-360: glyphs -> base64 characters -> ASCII.

1. Fingerprint: base64 of ASCII text puts only a few characters in the first slot of each 4-character group
   (that slot holds the top 6 bits of a byte).  Count distinct glyphs per slot in several reading orders.
2. Crib: base64-encode "This is the Zodiac speaking" and line it up with the first 36 glyphs.
3. Key: the full glyph -> base64 table (normal letter = same capital; mirrored letter = Atbash lowercase;
   shapes as found from context), then decode and check every byte is printable ASCII.

Writes results/solve.json.  Run from the repo root:
    /opt/homebrew/bin/python3.11 z360-fan-cipher/work/solve.py
"""
import base64, contextlib, io, json, os, string
from collections import Counter

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
rows = [ln.split() for ln in open(os.path.join(HERE, "transcription.txt")) if ln.strip() and not ln.startswith("#")]
T = [x for r in rows for x in r]
assert len(T) == 360

# ---- 1. positional fingerprint -------------------------------------------------------------
def slots(seq):
    return [len(set(seq[k::4])) for k in range(4)]

orders = {
    "rows, left to right (as printed)": T,
    "rows, reversed (last glyph first)": T[::-1],
    "columns, top to bottom": [T[r * 15 + c] for c in range(15) for r in range(24)],
}
fingerprint = {k: slots(v) for k, v in orders.items()}

# baseline: base64 of 270-byte slices of an English text (the Zen of Python, from the stdlib)
buf = io.StringIO()
with contextlib.redirect_stdout(buf):
    import this  # noqa: F401
zen = " ".join(buf.getvalue().split())
base = []
for s in range(0, len(zen) - 270, 90):
    base.append(slots(base64.b64encode(zen[s:s + 270].encode()).decode()))
fingerprint["baseline: base64 of English (mean of %d slices)" % len(base)] = [round(sum(b[k] for b in base) / len(base), 1) for k in range(4)]
slot0 = Counter(T[0::4]).most_common()

# ---- 2. crib ---------------------------------------------------------------------------------
crib = "This is the Zodiac speaking"
cb64 = base64.b64encode(crib.encode()).decode()
crib_pairs = {}
for g, c in zip(T, cb64):
    crib_pairs.setdefault(g, set()).add(c)
crib_pairs = {g: sorted(v) for g, v in crib_pairs.items()}

# ---- 3. key ----------------------------------------------------------------------------------
KEY = {c: c for c in "BCEFGHIJLNOPQRSTUVWXYZ"}                      # normal letters: themselves
atbash = {c: chr(ord("a") + ord("z") - ord(c)) for c in string.ascii_lowercase}
for m in "bcdefgklnpqrsyz":                                          # mirrored letters: Atbash lowercase
    KEY[m] = atbash[m]
KEY.update({"⊥": "g", "Λ": "e", "+": "c",                           # turned T, V, X -> Atbash of t, v, x
            "⊟": "z", "□": "s", "▲": "r", "Δ": "n", "⊕": "l", "−": "d",  # shapes for a, h, i, m, o, w
            "|": "0", "◨": "1", "⧅": "2", "⬔": "3", "⬕": "4", "■": "5", "⊙": "9"})
assert set(KEY) == set(T), set(T) ^ set(KEY)
assert len(set(KEY.values())) == len(KEY)                            # one glyph per base64 character

b64 = "".join(KEY[g] for g in T)
plain = base64.b64decode(b64, validate=True)
assert all(32 <= b < 127 for b in plain)
plain = plain.decode("ascii")

out = {
    "source": "https://www.reddit.com/r/codes/comments/pjftwp/zodiac_killers_z360_cipher/",
    "glyphs": len(T), "distinct_glyphs": len(set(T)),
    "fingerprint_distinct_per_slot": fingerprint,
    "slot0_counts": slot0,
    "crib": crib, "crib_base64": cb64, "crib_pairs": crib_pairs,
    "key": KEY,
    "base64_chars_without_glyph": [c for c in string.ascii_uppercase + string.ascii_lowercase + string.digits + "+/"
                                   if c not in KEY.values()],
    "base64": b64, "plaintext": plain, "bytes": len(plain),
}
json.dump(out, open(os.path.join(HERE, "results", "solve.json"), "w"), ensure_ascii=False, indent=1)
for k, v in fingerprint.items():
    print(f"{k:50s} {v}")
print("slot 0:", slot0)
print("crib pairs:", crib_pairs)
print("unused base64 chars:", out["base64_chars_without_glyph"])
print(b64)
print(plain)
