#!/usr/bin/env python3
"""Solve u/draconic_demon666's "I have a challenge" (r/Decoders 1ymdx26).

Cipher: every letter is replaced by the grey symbol printed above it on the
iPad on-screen keyboard (the character you get by "flicking" the key down).
Punctuation is left alone; the plaintext's quotation marks are written "}".

Run from the repo root or anywhere:  python3 -I work/solve.py
Writes results/*.txt and results/data.json (used by build_report.py).
"""
import json, re, os, collections, difflib

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
SRC = os.path.join(ROOT, "src")
RES = os.path.join(ROOT, "results")

# iPad keyboard (iPadOS 11+): letter key -> grey flick symbol on the same key
ROWS = [
    ("qwertyuiop", "1234567890"),
    ("asdfghjkl",  "@#$&*()'\""),
    ("zxcvbnm",    "%-+=/;:"),
]
ENC = {}
for letters, syms in ROWS:
    for a, b in zip(letters, syms):
        ENC[a] = b
DEC = {v: k for k, v in ENC.items()}
QUOTE = "}"            # the plaintext's quotation marks


def selftext(name):
    return json.load(open(os.path.join(SRC, name)))["data"][0]["selftext"]


def clean(raw):
    """Undo Reddit's markdown: auto-linked phone number, backslash escapes,
    hard-break double spaces. Then fold iOS smart quotes to straight ones."""
    body = raw.split("\n\n", 1)[1]               # drop the English intro line
    body = re.sub(r"\[([^\]]*)\]\(tel:[^)]*\)", r"\1", body)
    body = re.sub(r"\\(.)", r"\1", body)
    body = "\n".join(l.rstrip() for l in body.split("\n"))
    return body


def fold_quotes(s):
    return s.replace("“", '"').replace("”", '"') \
            .replace("‘", "'").replace("’", "'")


def decode(ct):
    out = []
    for ch in fold_quotes(ct):
        if ch in DEC:
            out.append(DEC[ch])
        elif ch == QUOTE:
            out.append('"')
        else:
            out.append(ch)
    return "".join(out)


def encode(pt):
    out = []
    for ch in pt.lower():
        if ch in ENC:
            out.append(ENC[ch])
        elif ch in '"“”':
            out.append(QUOTE)
        elif ch in "'’":
            out.append("'")        # never needed in this story
        else:
            out.append(ch)
    return "".join(out)


def words(s):
    return re.findall(r"[a-z]+", s.lower())


def main():
    os.makedirs(RES, exist_ok=True)
    raw_dec = selftext("post_1ymdx26_decoders.json")
    raw_cip = selftext("post_1ymdy7y_cipher_crosspost.json")
    story_raw = selftext("post_1qbb4a2_cosmichorror_plaintext.json")
    intro = raw_dec.split("\n\n", 1)[0]

    ct = clean(raw_dec)
    ct2 = clean(raw_cip)
    same_copy = ct == ct2

    pt = decode(ct)
    story = story_raw.split("\n\n", 1)[1]        # drop "So this is my first attempt..."
    story = "\n".join(l for l in story.split("\n") if l.strip())

    # --- symbol statistics -------------------------------------------------
    folded = fold_quotes(ct)
    cnt = collections.Counter(c for c in folded if c in DEC)
    used_letters = {DEC[c] for c in cnt}
    unused = [k for k in "abcdefghijklmnopqrstuvwxyz" if k not in used_letters]
    qcount = folded.count(QUOTE)
    nsym = sum(cnt.values())
    smart = collections.Counter(c for c in ct if c in "“”‘’")

    # --- word-by-word comparison with the published story -----------------
    a, b = words(pt), words(story)
    sm = difflib.SequenceMatcher(a=a, b=b, autojunk=False)
    diffs = []
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag != "equal":
            diffs.append({"tag": tag, "decoded": " ".join(a[i1:i2]),
                          "story": " ".join(b[j1:j2]), "word_index": i1})
    # letters missing from the ciphertext (all are g = "*")
    missing = []
    for d in diffs:
        if d["tag"] == "replace" and len(d["decoded"]) + 1 == len(d["story"]):
            # find the dropped letter
            x, y = d["decoded"], d["story"]
            k = next((i for i in range(len(x)) if x[i] != y[i]), len(x))
            missing.append({"decoded": x, "story": y, "letter": y[k]})
    # re-encoding round trip
    roundtrip = encode(pt) == "".join(
        QUOTE if c == QUOTE else c for c in fold_quotes(ct))

    # --- write results ----------------------------------------------------
    with open(os.path.join(RES, "ciphertext_transcription.txt"), "w") as f:
        f.write(ct + "\n")
    with open(os.path.join(RES, "plaintext_decoded.txt"), "w") as f:
        f.write(pt + "\n")
    with open(os.path.join(RES, "key.txt"), "w") as f:
        f.write("iPad keyboard flick cipher: letter -> symbol on the same key\n\n")
        for letters, syms in ROWS:
            f.write("  ".join(f"{l.upper()}={s}" for l, s in zip(letters, syms)) + "\n")
        f.write(f'\nquotation mark " -> {QUOTE}\n')
        f.write("smart quotes: “ ” = \" (L);  ‘ ’ = ' (K)\n")
        f.write("unused letters in this message: " + ", ".join(unused).upper() + "\n")
    with open(os.path.join(RES, "comparison_with_published_story.txt"), "w") as f:
        f.write(f"decoded words: {len(a)}; story words: {len(b)}; "
                f"matching ratio {sm.ratio():.4f}\n\n")
        for d in diffs:
            f.write(f"[{d['tag']}] decoded '{d['decoded']}'  vs story '{d['story']}'"
                    f"  (decoded word #{d['word_index']})\n")
    with open(os.path.join(RES, "symbol_frequencies.txt"), "w") as f:
        f.write(f"{nsym} letter symbols, {len(cnt)} distinct; quote mark }} x{qcount}\n\n")
        for c, n in cnt.most_common():
            f.write(f"{c}  {DEC[c].upper()}  {n:4d}  {100*n/nsym:5.2f}%\n")
        f.write("\nsmart-quote forms: " + ", ".join(
            f"U+{ord(c):04X} x{n}" for c, n in smart.items()) + "\n")

    data = {
        "intro": intro, "ct": ct, "pt": pt, "story": story,
        "same_copy": same_copy, "rows": ROWS, "quote": QUOTE,
        "freq": [[c, DEC[c], n] for c, n in cnt.most_common()],
        "nsym": nsym, "qcount": qcount, "unused": unused,
        "smart": {f"U+{ord(c):04X}": n for c, n in smart.items()},
        "diffs": diffs, "missing": missing, "roundtrip": roundtrip,
        "ratio": sm.ratio(), "nwords": len(a),
    }
    json.dump(data, open(os.path.join(RES, "data.json"), "w"), ensure_ascii=False, indent=1)

    print("r/Cipher copy identical after cleanup:", same_copy)
    print("symbols:", nsym, "distinct:", len(cnt), "unused letters:", unused)
    print("smart quotes:", dict(smart))
    print("words decoded:", len(a), "story:", len(b), "ratio %.4f" % sm.ratio())
    print("round trip ok:", roundtrip)
    for d in diffs:
        print(" ", d["tag"], repr(d["decoded"]), "->", repr(d["story"]))


if __name__ == "__main__":
    main()
