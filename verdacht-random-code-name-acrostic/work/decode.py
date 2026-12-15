"""Decode u/Verdacht's "Random Code" (r/decipher 7kl6gl, 2017-12-18) layer by layer and verify.

Run from anywhere:  python3 decode.py      (paths are relative to this file)
Writes ../results/decode.txt and ../results/layers.json; prints the same summary.

Layers
  0  Base64 text from the post (Arctic Shift record) == the copy in the user's queue.txt
  1  Base64 -> ASCII text of 213 space-separated 8-bit groups
  2  8-bit groups -> 213 bytes -> 34 given names (+ 0x1C, 0x1D, ',', '.', spaces)
  2b 0x1C / 0x1D are the low bytes of U+201C / U+201D (curly quotes) truncated by an
     8-bit binary converter; re-encoding the restored text with that truncation
     reproduces the post byte for byte
  3  first letter of each name (acrostic), punctuation kept:
     "People disappear," my father said that day.
"""
import base64
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "..", "src")
RES = os.path.join(HERE, "..", "results")

out_lines = []


def say(*a):
    s = " ".join(str(x) for x in a)
    out_lines.append(s)
    print(s)


def to_binary_text(s, truncate=True):
    """What a typical JS converter does: ("00000000" + c.charCodeAt(0).toString(2)).slice(-8)."""
    groups = []
    for ch in s:
        b = format(ord(ch), "b")
        groups.append(("00000000" + b)[-8:] if truncate else b.zfill(8))
    return " ".join(groups)


def main():
    post = json.load(open(os.path.join(SRC, "arcticshift_post_7kl6gl.json")))["data"][0]
    pp = json.load(open(os.path.join(SRC, "pullpush_submission_7kl6gl.json")))["data"][0]
    ct = post["selftext"].strip()
    queue_copy = open(os.path.join(SRC, "ciphertext_queue_copy.txt")).read().strip()
    say("== Layer 0: the post ==")
    say("author", post["author"], "| title", repr(post["title"]), "| created_utc", post["created_utc"],
        "| num_comments", post["num_comments"])
    say("selftext length", len(ct), "| Arctic Shift == pullpush:", ct == pp["selftext"].strip(),
        "| == user's queue.txt copy:", ct == queue_copy)
    assert re.fullmatch(r"[A-Za-z0-9+/]+=*", ct)

    say("\n== Layer 1: Base64 -> text ==")
    raw = base64.b64decode(ct, validate=True)
    l1 = raw.decode("ascii")
    groups = l1.split(" ")
    say("decoded bytes", len(raw), "| alphabet", sorted(set(l1)), "| groups", len(groups),
        "| group lengths", sorted(set(len(g) for g in groups)))
    say("first groups:", " ".join(groups[:6]), "...")

    say("\n== Layer 2: 8-bit binary -> bytes ==")
    vals = [int(g, 2) for g in groups]
    l2 = "".join(chr(v) for v in vals)
    ctrl = [(i, hex(v)) for i, v in enumerate(vals) if v < 32 or v > 126]
    say("bytes", len(vals), "| non-printable:", ctrl)
    say("text (control chars shown as <1C>/<1D>):")
    say("  " + l2.replace("\x1c", "<1C>").replace("\x1d", "<1D>"))

    say("\n== Layer 2b: why 0x1C and 0x1D? ==")
    for c in "“”":
        say(f"  U+{ord(c):04X} {c}  = {format(ord(c), '016b')} -> last 8 bits {format(ord(c) & 0xFF, '08b')}"
            f" = 0x{ord(c) & 0xFF:02X}")
    restored = l2.replace("\x1c", "“").replace("\x1d", "”")
    say("restored text:", restored)
    re_bin = to_binary_text(restored, truncate=True)
    re_b64 = base64.b64encode(re_bin.encode("ascii")).decode()
    say("re-encode restored text with 8-bit truncation -> Base64 identical to post:", re_b64 == ct)
    full_bin = to_binary_text(restored, truncate=False)
    say("(without truncation the two quote marks would have been 14-bit groups:",
        full_bin.split(" ")[0], ")")
    say("other 8-bit code pages put curly quotes elsewhere: cp1252 “=0x93 ”=0x94, MacRoman “=0xD2 ”=0xD3")

    say("\n== Layer 3: acrostic ==")
    names = re.findall(r"[A-Za-z]+", l2)
    initials = "".join(n[0] for n in names)
    say("names", len(names), ":", " ".join(names))
    say("initials:", initials)
    # rebuild with the cover text's punctuation: replace each name with its initial,
    # drop the spaces between names of the same word.  Word breaks are not marked in the
    # cover text, so the segmentation below is the obvious English one.
    words = ["People", "disappear", "my", "father", "said", "that", "day"]
    assert "".join(words).upper() == initials
    pt = "“People disappear,” my father said that day."
    say("plaintext:", pt)
    # positions of the punctuation in the name stream vs the plaintext
    k = 0
    seq = []
    for tok in re.findall(r"[A-Za-z]+|[^A-Za-z ]", restored):
        if tok.isalpha():
            seq.append(tok[0])
            k += 1
        else:
            seq.append(tok)
    say("name stream with punctuation in place:", "".join(seq))

    # per-name table (for the report)
    table = []
    pos = 0
    for m in re.finditer(r"[A-Za-z]+", l2):
        table.append({"name": m.group(0), "letter": m.group(0)[0], "byte_start": m.start(),
                      "byte_end": m.end()})
    json.dump({"base64": ct, "binary_text": l1, "bytes_text": l2, "restored": restored,
               "names": table, "initials": initials, "plaintext": pt},
              open(os.path.join(RES, "layers.json"), "w"), ensure_ascii=False, indent=1)
    with open(os.path.join(RES, "decode.txt"), "w") as f:
        f.write("\n".join(out_lines) + "\n")


if __name__ == "__main__":
    main()
