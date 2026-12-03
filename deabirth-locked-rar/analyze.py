"""Decode 'why not.txt' (DEABIRTH - REAL, locked inner archive) layer by layer.

Reads the raw UTF-16LE file with lone surrogates kept, folds every
look-alike glyph to the Latin letter it imitates, and runs the checks
reported in index.html. Writes analysis.json next to this script.

Run: /opt/homebrew/bin/python3.11 -I analyze.py
"""
import json, os, re, struct, unicodedata, zlib, html, random
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "source", "why-not.txt")

raw = open(SRC, "rb").read()
assert raw[:2] == b"\xff\xfe", "expected UTF-16LE BOM"
units = list(struct.unpack("<%dH" % ((len(raw) - 2) // 2), raw[2:]))

# split into lines on CR LF code units
lines, cur = [], []
for u in units:
    cur.append(u)
    if cur[-2:] == [13, 10]:
        lines.append(cur[:-2]); cur = []
lines.append(cur)

# ---------------------------------------------------------------- homoglyphs
# Unicode confusables.txt gives these directly; the rest are the shapes the
# fancy-text tools use them for (faux Cyrillic el for n, Greek san for m ...)
LOOKALIKE = {
    0x0251: ("a", "Latin alpha (confusables: a)"),
    0x13E7: ("d", "Cherokee TSU (confusables: d)"),
    0x0501: ("d", "Cyrillic Komi DE (confusables: d)"),
    0x0455: ("s", "Cyrillic DZE (confusables: s)"),
    0x0199: ("k", "Latin k with hook (confusables: k)"),
    0x03F3: ("j", "Greek YOT (confusables: j)"),
    0x0575: ("j", "Armenian YI (confusables: j)"),
    0x026D: ("l", "Latin l with retroflex hook (confusables: l)"),
    0x03C1: ("p", "Greek rho (confusables: p)"),
    0x07C0: ("0", "NKo digit zero (confusables: O/0)"),
    0x043B: ("n", "Cyrillic EL (faux-Cyrillic n)"),
    0x0509: ("n", "Cyrillic Komi LJE (faux-Cyrillic n)"),
    0x03FB: ("m", "Greek small SAN (looks like m)"),
}


def glyph_class(cp):
    if 0xFF01 <= cp <= 0xFF5E:
        return "fullwidth"
    if 0x00C0 <= cp <= 0x00FF:
        return "accented"
    if cp in LOOKALIKE:
        return "lookalike"
    if cp < 0x80:
        return "ascii"
    return "other"


def fold(cp):
    if cp in LOOKALIKE:
        return LOOKALIKE[cp][0]
    ch = chr(cp)
    k = unicodedata.normalize("NFKD", ch)
    k = "".join(c for c in k if not unicodedata.combining(c))
    return k


mash = []          # rows of glyph dicts for lines 3-5
for li in (3, 4, 5):
    row = []
    for cp in lines[li]:
        row.append({"cp": "%04X" % cp, "ch": chr(cp), "base": fold(cp),
                    "cls": glyph_class(cp),
                    "name": unicodedata.name(chr(cp), "?")})
    mash.append(row)

mash_plain = ["".join(g["base"] for g in row) for row in mash]

# keyboard geometry: share of keys on the home row and mash-like rolls
HOME = set("asdfghjkl;")
TOP = set("qwertyuiop[]")
BOT = set("zxcvbnm,./")
letters = [c for r in mash_plain for c in r if c not in " "]
row_share = {
    "home": sum(c in HOME for c in letters),
    "top": sum(c in TOP for c in letters),
    "bottom": sum(c in BOT for c in letters),
    "other": sum(c not in HOME | TOP | BOT for c in letters),
    "total": len(letters),
}
# English comparison: share of home-row letters in ordinary English text
EN = {"e": 12.7, "t": 9.1, "a": 8.2, "o": 7.5, "i": 7.0, "n": 6.7, "s": 6.3,
      "h": 6.1, "r": 6.0, "d": 4.3, "l": 4.0, "c": 2.8, "u": 2.8, "m": 2.4,
      "w": 2.4, "f": 2.2, "g": 2.0, "y": 2.0, "p": 1.9, "b": 1.5, "v": 1.0,
      "k": 0.8, "j": 0.15, "x": 0.15, "q": 0.1, "z": 0.07}
en_home = sum(v for k, v in EN.items() if k in HOME) / sum(EN.values())

freq = Counter(c for c in letters)

# which glyph styles each base letter took (random pick => no fixed key)
styles = {}
for row in mash:
    for g in row:
        if g["base"].isalpha():
            styles.setdefault(g["base"], Counter())[g["ch"]] += 1
styles = {k: dict(v) for k, v in sorted(styles.items())}

# style stream as bits: fullwidth=1 / everything else=0, read as 8-bit ASCII
cls_stream = [g["cls"] for row in mash for g in row if g["base"].strip()]
bits = "".join("1" if c == "fullwidth" else "0" for c in cls_stream)


def bits_to_text(b):
    out = []
    for i in range(0, len(b) - 7, 8):
        v = int(b[i:i + 8], 2)
        out.append(chr(v) if 32 <= v < 127 else ".")
    return "".join(out)


bit_reads = {
    "fullwidth=1, MSB first": bits_to_text(bits),
    "fullwidth=0, MSB first": bits_to_text(bits.translate(str.maketrans("01", "10"))),
    "fullwidth=1, 5-bit A=1": "".join(
        chr(64 + int(bits[i:i + 5], 2)) if 1 <= int(bits[i:i + 5], 2) <= 26 else "."
        for i in range(0, len(bits) - 4, 5)),
}

# Caesar / Atbash on the folded mash: best English-ish score
COMMON = set("the and you that was for are with his they this have from one had "
             "word but not what all were when your can said there use each which "
             "she how their will other about out many then them these some her "
             "would make like him into time has look two more write see number "
             "way could people than first water been call who its now find long "
             "down day did get come made may part game death birth baby blood "
             "help why ask not".split())


def word_hits(t):
    toks = re.findall(r"[a-z]{3,}", t)
    return sum(t.count(w) for w in COMMON if len(w) >= 3)


flat = "".join(c for c in "".join(mash_plain) if c.isalpha())
shift_scores = []
for s in range(26):
    t = "".join(chr((ord(c) - 97 + s) % 26 + 97) for c in flat)
    shift_scores.append({"shift": s, "text": t, "hits": word_hits(t)})
atbash = "".join(chr(219 - ord(c)) for c in flat)

# null: same letter multiset, shuffled 2000 times, word hits distribution
rng = random.Random(1)
null_hits = []
for _ in range(2000):
    l = list(flat); rng.shuffle(l)
    null_hits.append(word_hits("".join(l)))
null_hits.sort()

# ---------------------------------------------------------------- line 6
ent = "".join(chr(u) for u in lines[6])
ent_dec = html.unescape(ent)
ent_plain = unicodedata.normalize("NFKC", ent_dec).replace(" ", " ").replace("﻿", "")

# ---------------------------------------------------------------- lines 7-10
def script_units(line):
    """Pair surrogates where possible; report orphans."""
    out, i = [], 0
    while i < len(line):
        u = line[i]
        if 0xD800 <= u <= 0xDBFF and i + 1 < len(line) and 0xDC00 <= line[i + 1] <= 0xDFFF:
            cp = 0x10000 + ((u - 0xD800) << 10) + (line[i + 1] - 0xDC00)
            out.append({"kind": "pair", "units": ["%04X" % u, "%04X" % line[i + 1]],
                        "cp": "%05X" % cp, "ch": chr(cp), "base": fold(cp)})
            i += 2
            continue
        if 0xD800 <= u <= 0xDBFF:
            out.append({"kind": "lone-high", "units": ["%04X" % u], "cp": None,
                        "ch": "�", "base": "·"})
        elif 0xDC00 <= u <= 0xDFFF:
            # what the orphan would be with the usual D835 partner
            cp = 0x10000 + ((0xD835 - 0xD800) << 10) + (u - 0xDC00)
            out.append({"kind": "lone-low", "units": ["%04X" % u], "cp": "%05X" % cp,
                        "ch": "�", "base": fold(cp), "would_be": chr(cp)})
        else:
            out.append({"kind": "bmp", "units": ["%04X" % u], "cp": "%04X" % u,
                        "ch": chr(u), "base": fold(u)})
        i += 1
    return out


script_lines = [script_units(lines[i]) for i in (7, 8, 9, 10)]
script_plain = ["".join(g["base"] for g in row) for row in script_lines]

# the repeated block
BLOCK = [0xDCBD, 0xD835, 0xDCBE, 0xD835, 0xDCBF, 0xD835, 0xDCC0, 0xD835, 0xDCC1,
         0xD835, 0xDCC2, 0x31, 0xDCB3, 0xD835, 0xDCB4, 0xD835, 0xDCB5, 0x32,
         0x33, 0x34, 0x35, 0x36, 0x37, 0xD835, 0xDCC3, 0x2134, 0xD835]


def find_all(seq, pat):
    return [i for i in range(len(seq) - len(pat) + 1) if seq[i:i + len(pat)] == pat]


block_hits = {i: find_all(lines[i], BLOCK) for i in (7, 8, 9, 10)}

orphans = Counter()
for row in script_lines:
    for g in row:
        if g["kind"] != "pair" and g["kind"] != "bmp":
            orphans[g["kind"]] += 1
pairs = sum(1 for row in script_lines for g in row if g["kind"] == "pair")

# ---------------------------------------------------------------- tail
tail = []
for i in range(11, 22, 2):
    cp = lines[i][0]
    label = "".join(chr(u) for u in lines[i + 1]) if i + 1 < len(lines) else ""
    tail.append({"glyph": chr(cp), "cp": "%04X" % cp, "label": label,
                 "name": unicodedata.name(chr(cp), "?"),
                 "label_matches": label.upper() == "%04X" % cp})

result = {
    "file": {"bytes": len(raw), "crc32": "%08X" % zlib.crc32(raw),
             "code_units": len(units), "lines": len(lines)},
    "line0": "".join(chr(u) for u in lines[0]),
    "line2": "".join(chr(u) for u in lines[2]),
    "mash": mash,
    "mash_plain": mash_plain,
    "row_share": row_share,
    "english_home_share": en_home,
    "mash_freq": dict(freq.most_common()),
    "styles": styles,
    "style_bits": bits,
    "bit_reads": bit_reads,
    "caesar_best": sorted(shift_scores, key=lambda r: -r["hits"])[:3],
    "caesar_null_p95": null_hits[int(0.95 * len(null_hits))],
    "caesar_null_max": null_hits[-1],
    "atbash": atbash,
    "entities_raw": ent,
    "entities_decoded": ent_dec,
    "entities_plain": ent_plain,
    "script_lines": script_lines,
    "script_plain": script_plain,
    "block_hits": block_hits,
    "script_pairs": pairs,
    "script_orphans": dict(orphans),
    "tail": tail,
}
json.dump(result, open(os.path.join(HERE, "analysis.json"), "w"), ensure_ascii=False, indent=1)

print("file", result["file"])
print("line0", result["line0"]); print("line2", result["line2"])
for p in mash_plain:
    print("MASH:", p)
print("rows", row_share, "home share %.2f vs English %.2f" % (row_share["home"] / row_share["total"], en_home))
print("freq", result["mash_freq"])
print("styles", styles)
print("bits", bits, len(bits))
for k, v in bit_reads.items():
    print(" ", k, v)
print("caesar best", [(r["shift"], r["hits"]) for r in result["caesar_best"]], "null p95", result["caesar_null_p95"], "max", result["caesar_null_max"])
print("entities ->", ent_plain)
for p in script_plain:
    print("SCRIPT:", p)
print("block hits", block_hits, "pairs", pairs, "orphans", dict(orphans))
for t in tail:
    print("TAIL", t)
