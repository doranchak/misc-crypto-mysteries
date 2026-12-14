"""Solve r/codes 1yj1yk4: acrostic key + Vigenere (letters only, case kept).

Also shows that the key falls out of the URL alone (known-plaintext on
'github.io'), without the acrostic.  Writes results/*.txt.
"""
import os
HERE = os.path.dirname(os.path.abspath(__file__))
RES = os.path.join(os.path.dirname(HERE), "results")

CT_LINES = ["ilf ezsg mt be",
            "ybfsbpsuj.hjeljf.jp/Fqqvbf/",
            "lrs xif hsgh jt eyamq",
            "slhxeupc"]
CT = " ".join(CT_LINES)          # the image wraps one sentence over 4 lines
POEM = ["People rarely look twice at a quiet picture.",
        "Every detail you skip is a door you leave closed.",
        "Brightness is the cheapest tool you own.",
        "Beneath the dark, most things are still there.",
        "Listen for what the image is not saying.",
        "Eyes adjust. Patience helps."]

def vig(text, key, sign):
    """sign=+1 encrypt, -1 decrypt.  Key advances on letters only."""
    out, i = [], 0
    for ch in text:
        if ch.isalpha():
            b = 65 if ch.isupper() else 97
            k = ord(key[i % len(key)].upper()) - 65
            out.append(chr((ord(ch) - b + sign * k) % 26 + b)); i += 1
        else:
            out.append(ch)
    return "".join(out)

log = []
key = "".join(l[0] for l in POEM).upper()
log.append(f"acrostic of the six lines: {key}")
pt = vig(CT, key, -1)
log.append(f"decrypt: {pt}")
assert vig(pt, key, +1) == CT

# --- known-plaintext route: '.jp' looks like '.io' shifted by one; the host
# before it then reads as github.io.  Key letters = ct - pt.
letters = [c for c in CT if c.isalpha()]
crib = "githubio"
pos = CT.index("hjeljf.jp")
lpos = sum(1 for c in CT[:pos] if c.isalpha())     # letter index of 'h'
frag = "".join(chr((ord(c.lower()) - ord(p)) % 26 + 65)
               for c, p in zip([x for x in CT[pos:pos + 9] if x.isalpha()], crib))
log.append(f"crib 'githubio' at letter #{lpos}: key fragment {frag}")
# fragment BBLEPEBB has period 6; rotate it to letter 0
period = 6
rot = "".join(frag[(j - lpos) % period] for j in range(period))
log.append(f"period {period}, aligned to letter 0: {rot}  (same as acrostic: {rot == key})")

# every Caesar shift fails (sanity check that this is not a plain shift)
common = {"the", "is", "and", "at", "door", "word"}
caesar_hits = [s for s in range(26) if len(common & set(vig(CT, chr(65 + s), -1).split())) >= 2]
log.append(f"Caesar shifts giving >=2 common words: {caesar_hits}")

# alignment table
rows = []
i = 0
for ch in CT:
    if ch.isalpha():
        k = key[i % len(key)]
        rows.append(f"{i:2d}  {ch}  {k} (-{ord(k)-65:2d})  {vig(ch, k, -1)}")
        i += 1
log.append(f"{i} letters, key repeats {i/len(key):.1f} times")

open(os.path.join(RES, "transcription.txt"), "w").write("\n".join(CT_LINES) + "\n")
open(os.path.join(RES, "plaintext.txt"), "w").write(pt + "\n")
open(os.path.join(RES, "alignment.txt"), "w").write("idx ct key       pt\n" + "\n".join(rows) + "\n")
open(os.path.join(RES, "solve.txt"), "w").write("\n".join(log) + "\n")
print("\n".join(log))
