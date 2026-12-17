#!/usr/bin/env python3
"""Decode r/Decoders 1ymlpbx ("need help -") and compare it with 1ym65ol.

Usage (standard library only, run from anywhere):
    python3 -I work/repost-1ymlpbx/decode.py src/repost-1ymlpbx/reddit-post-arctic-shift.json \
        src/repost-1ymlpbx/decoders-posts-with-this-string.json results/repost-1ymlpbx

Scheme (base-128, "curious" alphabet):
    character -> 7-bit value v:  U+0020..U+007F -> v = code point
                                 U+0100..U+011F -> v = code point - 0x100
    values -> 7-bit groups, most significant bit first -> bit string
    bit string -> 8-bit bytes; the 0..6 leftover bits are zero padding
"""
import json
import re
import sys
from collections import Counter
from pathlib import Path


def unescape_md(s):
    """Remove Reddit/markdown backslash escapes: '\\x' -> 'x'."""
    return re.sub(r"\\(.)", r"\1", s, flags=re.S)


def char_to_val(c):
    o = ord(c)
    if 0x20 <= o <= 0x7F:
        return o
    if 0x100 <= o <= 0x11F:
        return o - 0x100
    if o == 0x17F:  # guess for value 127 (never seen)
        return 127
    raise ValueError(f"U+{o:04X} not in alphabet")


def val_to_char(v):
    if v < 32:
        return chr(0x100 + v)
    if v == 127:
        return "ſ"  # guess
    return chr(v)


def decode_vals(vals):
    bits = "".join(f"{v:07b}" for v in vals)
    n = len(bits) // 8
    data = bytes(int(bits[8 * i:8 * i + 8], 2) for i in range(n))
    return data, bits[8 * n:]


def encode_bytes(data):
    bits = "".join(f"{b:08b}" for b in data)
    bits += "0" * (-len(bits) % 7)
    return "".join(val_to_char(int(bits[i:i + 7], 2)) for i in range(0, len(bits), 7))


def main():
    post_path, both_path, out_dir = (Path(a) for a in sys.argv[1:4])
    out_dir.mkdir(parents=True, exist_ok=True)
    log = []

    def p(*a):
        line = " ".join(str(x) for x in a)
        print(line)
        log.append(line)

    post = json.loads(post_path.read_text(encoding="utf-8"))["data"][0]
    raw = post["selftext"]
    ct = unescape_md(raw)
    p(f"post {post['id']} by u/{post['author']}, title {post['title']!r}")
    p(f"stored markdown: {len(raw)} chars; displayed text: {len(ct)} chars")

    # identical to the earlier post?
    both = json.loads(both_path.read_text(encoding="utf-8"))["data"]
    texts = {q["id"]: q["selftext"] for q in both}
    if "1ym65ol" in texts:
        p("identical to 1ym65ol stored markdown:", texts["1ym65ol"] == raw)

    # character set
    cps = [ord(c) for c in ct]
    asc = sorted({c for c in ct if ord(c) < 0x80})
    ext = sorted({c for c in ct if ord(c) >= 0x100})
    p(f"ASCII range U+{min(o for o in cps if o < 0x80):04X}..U+{max(o for o in cps if o < 0x80):04X},"
      f" {len(asc)} distinct; Latin Extended-A {len(ext)} distinct:"
      f" U+{min(map(ord, ext)):04X}..U+{max(map(ord, ext)):04X}")
    p("characters in U+0080..U+00FF:", sum(1 for o in cps if 0x80 <= o <= 0xFF))

    vals = [char_to_val(c) for c in ct]
    data, leftover = decode_vals(vals)
    pt = data.decode("ascii")
    printable = sum(32 <= b < 127 for b in data)
    p(f"{len(vals)} symbols x 7 = {len(vals) * 7} bits -> {len(data)} bytes + leftover {leftover!r}")
    p(f"printable ASCII bytes: {printable}/{len(data)}")
    p("PLAINTEXT:", pt)
    rt = encode_bytes(data)
    p("re-encode == posted text:", rt == ct)
    p("bit balance per position (count of 1s, MSB..LSB):",
      [sum((v >> (6 - k)) & 1 for v in vals) for k in range(7)])
    p("distinct symbols used:", len(set(vals)), "of 128")

    # keeping the markdown backslashes breaks it
    vals_raw = [char_to_val(c) for c in raw]
    d_raw, _ = decode_vals(vals_raw)
    p(f"decoding the stored markdown as-is: {sum(32 <= b < 127 for b in d_raw)}/{len(d_raw)} printable bytes")

    (out_dir / "plaintext.txt").write_text(pt + "\n", encoding="utf-8")
    (out_dir / "ciphertext.txt").write_text(ct + "\n", encoding="utf-8")
    table = [{"value": v, "char": val_to_char(v), "codepoint": f"U+{ord(val_to_char(v)):04X}",
              "count": vals.count(v), "guess": v == 127} for v in range(128)]
    res = {
        "post_id": post["id"],
        "stored_markdown": raw,
        "ciphertext": ct,
        "values": vals,
        "bytes_hex": data.hex(),
        "leftover_bits": leftover,
        "plaintext": pt,
        "roundtrip_ok": rt == ct,
        "identical_to_1ym65ol": texts.get("1ym65ol") == raw,
        "alphabet": table,
        "symbol_counts": {val_to_char(v): n for v, n in sorted(Counter(vals).items())},
    }
    (out_dir / "results.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    (out_dir / "decode_output.txt").write_text("\n".join(log) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
