#!/usr/bin/env python3
"""Decode r/DecodeMe 9qr34k ("Should be pretty easy.. DO NOT USE GOOGLE").

Reads the archived post record and the LingoJam "Wingdings Translator" pages
(2018 Wayback copy + 2026 live copy), extracts the translator's charMap,
inverts it, decodes the post and checks that re-encoding the plaintext
reproduces the post byte for byte.  Writes results/decode.txt and
results/charmap.json.  All paths are relative to this script's folder.
"""
import json
import os
import re
import sys
import unicodedata

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
SRC = os.path.join(ROOT, "src")
RES = os.path.join(ROOT, "results")


def load_charmap(path):
    html = open(path, encoding="utf-8").read()
    m = re.search(r"var charMap =\s*(\{.*?\});", html, re.S)
    if not m:
        raise SystemExit("charMap not found in " + path)
    return json.loads(m.group(1))


def main():
    post = json.load(open(os.path.join(SRC, "pullpush-post-9qr34k.json"), encoding="utf-8"))["data"][0]
    ct = post["selftext"]
    cm18 = load_charmap(os.path.join(SRC, "lingojam-WingdingsTranslator-wayback-20181130.html.txt"))
    cm26 = load_charmap(os.path.join(SRC, "lingojam-WingdingsTranslator-2026-12-15.html.txt"))

    out = []
    out.append("post id 9qr34k by u/%s, created_utc %d" % (post["author"], post["created_utc"]))
    out.append("title: " + post["title"])
    out.append("selftext (%d code points): %r" % (len(ct), ct))
    out.append("")
    out.append("code points:")
    for ch in ct:
        out.append("  U+%04X  %s" % (ord(ch), unicodedata.name(ch, "?")))
    out.append("")

    # The two translator snapshots must agree on every key used here.
    diff = sorted(k for k in set(cm18) | set(cm26) if cm18.get(k) != cm26.get(k))
    out.append("charMap entries 2018: %d, 2026: %d, differing keys: %s" % (len(cm18), len(cm26), diff))

    # Invert the 2018 map (several punctuation keys share the placeholder; keep all).
    inv = {}
    for k, v in cm18.items():
        inv.setdefault(v, []).append(k)

    # Tokenise the post into translator outputs (longest match), spaces pass through.
    vals = sorted(inv, key=len, reverse=True)
    i, pt, tokens = 0, [], []
    while i < len(ct):
        if ct[i] == " ":
            pt.append(" ")
            tokens.append((" ", " "))
            i += 1
            continue
        for v in vals:
            if ct.startswith(v, i):
                keys = inv[v]
                pt.append(keys[0] if len(keys) == 1 else "[" + "|".join(keys) + "]")
                tokens.append((v, keys))
                i += len(v)
                break
        else:
            raise SystemExit("unmapped char at %d: U+%04X" % (i, ord(ct[i])))
    plain = "".join(pt)
    out.append("decoded: " + plain)

    re_enc = "".join(cm18.get(c, c) for c in plain)
    out.append("re-encode(decoded) == selftext: %s" % (re_enc == ct))
    out.append("")
    out.append("token table (Unicode glyph -> Wingdings key):")
    for v, keys in tokens:
        if v == " ":
            continue
        out.append("  %s  U+%04X %-40s -> %s" % (v[0], ord(v[0]), unicodedata.name(v[0], "?"), keys))

    os.makedirs(RES, exist_ok=True)
    open(os.path.join(RES, "decode.txt"), "w", encoding="utf-8").write("\n".join(out) + "\n")
    json.dump(cm18, open(os.path.join(RES, "charmap.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=0)
    print("\n".join(out))


if __name__ == "__main__":
    sys.exit(main())
