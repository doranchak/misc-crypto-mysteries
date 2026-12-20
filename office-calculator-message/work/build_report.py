#!/usr/bin/env python3
"""Build ../index.html for the office-calculator message report.

Run:  python3 -I work/build_report.py
(reads results/decode.json written by work/decode.py for the dictionary check)
"""
import html
import json
import os
from collections import Counter, defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)

POST = "https://www.reddit.com/r/codes/comments/7riaxe/a_secret_message_created_with_an_office_calculator/"
UNDELETE = "https://undelete.pullpush.io/r/codes/comments/7riaxe/?show=all&sort=top"
IMGUR = "https://imgur.com/tEHkFbM"

# Ciphertext groups as posted, cut into look-alike tokens.
# Each word: list of (token, letter, flag). flag "" = normal,
# "short" = one stroke missing in the posted text, "odd" = unexpected form.
# A group holding two words run together has two word lists.
SEG = [
    ("70", [[("7", "T"), ("0", "O")]], ""),
    ("133", [[("13", "B"), ("3", "E")]], ""),
    ("76011357", [[("76", "H"), ("0", "O"), ("11", "N"), ("3", "E"), ("5", "S"), ("7", "T")]], ","),
    ("7763", [[("7", "T"), ("76", "H"), ("3", "E")]], ""),
    ("13357", [[("13", "B"), ("3", "E"), ("5", "S"), ("7", "T")]], ""),
    ("776119", [[("7", "T"), ("76", "H"), ("1", "I"), ("1", "N", "short"), ("9", "G")]], ""),
    ("904√√111", [[("9", "Y"), ("0", "O"), ("4", "U")], [("√√", "W"), ("1", "I"), ("1", "L"), ("1", "L")]], ""),
    ("123631√3", [[("12", "R"), ("3", "E"), ("6", "C"), ("3", "E"), ("1", "I"), ("√", "V"), ("3", "E")]], ""),
    ("15", [[("1", "I"), ("5", "S")]], ""),
    ("7763", [[("7", "T"), ("76", "H"), ("3", "E")]], ""),
    ("71243", [[("7", "T"), ("12", "R"), ("4", "U"), ("3", "E")]], ""),
    ("11134111119", [[("111", "M"), ("3", "E"), ("4", "A"), ("11", "N"), ("1", "I"), ("11", "N"), ("9", "G")]], ""),
    ("01=", [[("0", "O"), ("1=", "F")]], ""),
    ("90412", [[("9", "Y"), ("0", "O"), ("4", "U"), ("12", "R")]], ""),
    ("111=3", [[("1", "L"), ("1", "I"), ("1=", "F"), ("3", "E")]], ""),
    ("41112", [[("4", "A"), ("11", "N"), ("12", "D", "odd")]], ""),
    ("√√7647", [[("√√", "W"), ("76", "H"), ("4", "A"), ("7", "T")]], ""),
    ("904", [[("9", "Y"), ("0", "O"), ("4", "U")]], ""),
    ("11√3", [[("1", "L"), ("1", "I"), ("√", "V"), ("3", "E")]], ""),
    ("1=012", [[("1=", "F"), ("0", "O"), ("12", "R")]], "."),
]

RAW = ("70 133 76011357, 7763 13357 776119 904√√111 123631√3 15 7763 71243 "
       "11134111119 01= 90412 111=3 41112 √√7647 904 11√3 1=012")

PLAIN = ("TO BE HONEST, THE BEST THING YOU WILL RECEIVE IS THE TRUE MEANING "
         "OF YOUR LIFE AND WHAT YOU LIVE FOR.")

HOW = {
    "0": "already an O",
    "1": "a single stroke, used for both I and L",
    "11": "two posts: an N without its diagonal (lower-case n has two legs too)",
    "111": "three posts: the legs of a lower-case m",
    "12": "a stem plus the 2's bowl and leg: <code>|2</code>, the old leetspeak R",
    "13": "a stem plus the 3's two bumps: <code>|3</code>",
    "1=": "a stem with two bars sticking out to the right",
    "3": "a backwards E",
    "4": "4 = A is standard leetspeak; the open 4's two uprights also pass for a U",
    "5": "an S with one corner",
    "6": "a C with a loop closing it",
    "7": "a T with its left arm missing",
    "76": "the only pair with no obvious picture: maybe the 7 as a post and the 6 as a lower-case h (tall stem, rounded shoulder). It reads H in all five places",
    "9": "a 9 is a lower-case g, and on a seven-segment display it is also the usual y",
    "√": "the root key's tick is a V with a tail",
    "√√": "two Vs make a W",
}
TOKEN_ORDER = ["0", "1", "11", "111", "12", "13", "1=", "3", "4", "5", "6", "7", "76", "9", "√", "√√"]


def esc(s):
    return html.escape(s, quote=True)


def caps(tok):
    return "".join('<span class="cap">%s</span>' % esc(ch) for ch in tok)


def build():
    dec = json.load(open(os.path.join(ROOT, "results", "decode.json")))
    words_info = {w["cipher"]: w for w in dec["words"]}

    # counts
    tok_letters = defaultdict(Counter)
    letter_toks = defaultdict(Counter)
    for grp, words, _ in SEG:
        for w in words:
            for item in w:
                t, L = item[0], item[1]
                flag = item[2] if len(item) > 2 else ""
                if flag:
                    continue
                tok_letters[t][L] += 1
                letter_toks[L][t] += 1
    decoded = []
    for grp, words, punct in SEG:
        decoded.append(" ".join("".join(i[1] for i in w) for w in words) + punct)
    assert " ".join(decoded) == PLAIN, " ".join(decoded)
    # the posted text has no final full stop; the plaintext gets one
    assert " ".join(g + p.replace(".", "") for g, _, p in SEG) == RAW, "segmentation does not match ciphertext"
    for grp, words, _ in SEG:
        assert "".join(i[0] for w in words for i in w) == grp, grp

    # ---- visualizer
    vis = []
    for gi, (grp, words, punct) in enumerate(SEG):
        parts = []
        for wi, w in enumerate(words):
            if wi:
                parts.append('<span class="join" title="no space here in the posted text: two words run together">·</span>')
            for item in w:
                t, L = item[0], item[1]
                flag = item[2] if len(item) > 2 else ""
                cls = "tok" + (" " + flag if flag else "")
                tip = {"short": "posted as one 1; N is 11 everywhere else (THING needs 7761119)",
                       "odd": "D: written 12, the same as R (or a slip for 10)"}.get(flag, "%s = %s" % (t, L))
                parts.append('<span class="%s" data-t="%s" title="%s"><span class="caps">%s</span><b>%s</b></span>'
                             % (cls, esc(t), esc(tip), caps(t), esc(L)))
        if punct.replace(".", ""):  # the closing full stop is not in the posted text
            parts.append('<span class="punct">%s</span>' % esc(punct.replace(".", "")))
        vis.append('<span class="grp" data-g="%d">%s</span>' % (gi, "".join(parts)))
    vis_html = "\n".join(vis)

    # ---- transcription table
    trows = []
    for gi, (grp, words, punct) in enumerate(SEG):
        segs = " / ".join(" | ".join(i[0] for i in w) for w in words)
        reading = " ".join("".join(i[1] for i in w) for w in words)
        note = ""
        if grp == "776119":
            note = "one <code>1</code> short: THING = <code>7|76|1|11|9</code>"
        elif grp == "904√√111":
            note = "two words with no space between them"
        elif grp == "41112":
            note = "D written <code>12</code> (the R form), or a slip for <code>41110</code>"
        trows.append("<tr><td class=n>%d</td><td class=ct>%s%s</td><td class=ct>%s</td><td><b>%s</b></td><td class=small>%s</td></tr>"
                     % (gi + 1, esc(grp), esc(punct.replace(".", "")), esc(segs), esc(reading), note))

    # ---- key table token -> letters
    krows = []
    for t in TOKEN_ORDER:
        c = tok_letters[t]
        lets = ", ".join("%s&nbsp;(%d)" % (L, n) for L, n in sorted(c.items(), key=lambda kv: -kv[1]))
        krows.append('<tr data-t="%s"><td class="kc">%s</td><td class="L">%s</td><td class="n">%d</td><td>%s</td></tr>'
                     % (esc(t), caps(t), lets, sum(c.values()), HOW[t]))
    # letter -> tokens
    lrows = []
    for L in "ABCDEFGHIJKLMNOPQRSTUVWXYZ":
        c = letter_toks.get(L)
        if L == "D":
            cell = '<span class="caps">%s</span> <span class="small">once, in AND (<code>41112</code>); same form as R, maybe a slip for <code>10</code></span>' % caps("12")
            n = 1
        elif c:
            cell = " ".join('<span class="caps" data-t="%s">%s</span>' % (esc(t), caps(t)) for t, _ in c.most_common())
            n = sum(c.values())
        else:
            cell = '<span class="small">not in the message</span>'
            n = 0
        lrows.append('<tr class="%s"><td class="L">%s</td><td>%s</td><td class="n">%s</td></tr>'
                     % ("" if n else "unused", L, cell, n if n else ""))

    # ---- dictionary check table
    drows = []
    for grp, words, punct in SEG:
        w = words_info[grp]
        fitted = ", ".join(s for s, _ in w["fitted_key_words"]) or ""
        if not fitted and w.get("two_word_readings"):
            fitted = w["two_word_readings"][0][0] + " (as two words)"
        if not fitted:
            fx = w.get("one_edit_fixes", [])
            fitted = "<i>none</i>; one key off: " + ", ".join(
                "%s (%s)" % (esc(s), esc(e)) for s, d, e, t in fx[:3])
        loose = ", ".join(s for s, _ in w["loose_table_words"])
        if not loose and w.get("two_word_readings"):
            loose = "no single word (it is two words run together)"
        drows.append("<tr><td class=ct>%s</td><td>%s</td><td class=n>%d</td><td class=small>%s</td></tr>"
                     % (esc(grp), fitted, w["loose_table_count"], esc(loose) or "<i>none</i>"))

    # upside-down (BEGHILOS) reading for the ruled-out section
    UD = {"0": "O", "1": "I", "2": "Z", "3": "E", "4": "h", "5": "S", "6": "g", "7": "L", "8": "B", "9": "G"}
    ud = " ".join("".join(UD.get(ch, "?") for ch in reversed(g)) for g, _, _ in reversed(SEG[:6]))

    keyjs = json.dumps({t: "".join(sorted(tok_letters[t], key=lambda L: -tok_letters[t][L])) for t in TOKEN_ORDER},
                       ensure_ascii=False)
    enc = {}
    for L, c in letter_toks.items():
        enc[L] = c.most_common(1)[0][0]
    encjs = json.dumps(dict(sorted(enc.items())), ensure_ascii=False)

    page = TEMPLATE
    for k, v in {
        "%%POST%%": POST, "%%UNDELETE%%": UNDELETE, "%%IMGUR%%": IMGUR,
        "%%RAW%%": esc(RAW), "%%PLAIN%%": esc(PLAIN), "%%VIS%%": vis_html,
        "%%TROWS%%": "\n".join(trows), "%%KROWS%%": "\n".join(krows),
        "%%LROWS%%": "\n".join(lrows), "%%DROWS%%": "\n".join(drows),
        "%%UD%%": esc(ud), "%%KEYJS%%": keyjs, "%%ENCJS%%": encjs,
    }.items():
        page = page.replace(k, v)
    assert "%%" not in page
    with open(os.path.join(ROOT, "index.html"), "w") as f:
        f.write(page)
    print("wrote index.html", len(page), "bytes")
    print("token counts:", {t: dict(tok_letters[t]) for t in TOKEN_ORDER})


TEMPLATE = open(os.path.join(HERE, "template.html"), encoding="utf-8").read()

if __name__ == "__main__":
    build()
