#!/usr/bin/env python3
"""Decode the r/codes 7riaxe "office calculator" message.

Each letter is written with one to three calculator key labels (digits, the
square-root sign and the equals sign) that together look like the letter, e.g.
13 = B, 12 = R, 1= = F, √√ = W, 111 = M.

The script
  1. enumerates every way to cut each ciphertext word into key tokens,
  2. maps tokens to letters with (a) the fitted key and (b) a looser
     "anything that could look like it" table,
  3. keeps only parses that are English words (Norvig count_1w top 50k),
  4. for words with no exact parse, tries every single-character edit
     (insert / delete / substitute one key label) and lists the words reachable.

Run:  python3 -I work/decode.py   (from the report folder or anywhere)
Writes results/decode.txt and results/decode.json.
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)

CIPHERTEXT = ("70 133 76011357, 7763 13357 776119 904√√111 123631√3 15 7763 71243 "
              "11134111119 01= 90412 111=3 41112 √√7647 904 11√3 1=012")

# Fitted key: token -> letters it stands for in this message.
KEY = {
    "0": "O", "1": "IL", "11": "N", "111": "M", "12": "R", "13": "B",
    "1=": "F", "3": "E", "4": "AU", "5": "S", "6": "C", "7": "T",
    "76": "H", "9": "YG", "√": "V", "√√": "W",
}

# Looser look-alike table (every reading a person might try), used to show the
# answer is not forced by a hand-picked key.
LOOSE = {
    "0": "OD", "1": "ILJ", "11": "NUH", "111": "MW", "10": "D", "12": "R",
    "13": "B", "1=": "FE", "2": "Z", "3": "E", "4": "AUHY", "5": "S",
    "6": "GCB", "7": "TL", "76": "H", "8": "B", "9": "GYQP", "√": "V",
    "√√": "W", "=": "",
}

# Two groups have no exact parse; these readings are picked by the sentence
# around them (see the one-edit lists printed for each).
CONTEXT = {"776119": "THING",   # 7761119 = T|H|I|N|G: one '1' short
           "41112": "AND"}      # A|N|D with D written 12 (= R) or a slip for 10

KEYCHARS = list("0123456789√=")
COMMON = 1000  # a run-together pair must be two of the 1000 commonest words


def load_words():
    words = {}
    with open(os.path.join(HERE, "count_1w_top50k.txt")) as f:
        for i, line in enumerate(f):
            w, c = line.split("\t")
            w = w.upper()
            if w.isalpha() and (len(w) > 1 or w in ("A", "I")):
                words[w] = i  # rank
    return words


def parses(word, table):
    """Yield (tokens, letter-string) for every tokenisation of word."""
    out = []

    def rec(i, toks, letters):
        if i == len(word):
            out.append((tuple(toks), "".join(letters)))
            return
        for L in (3, 2, 1):
            t = word[i:i + L]
            if len(t) == L and t in table:
                vals = table[t] or [""]
                for v in vals:
                    rec(i + L, toks + [t], letters + [v])
    rec(0, [], [])
    return out


def dict_parses(word, table, words):
    hits = {}
    for toks, s in parses(word, table):
        if s in words:
            hits.setdefault(s, toks)
    return sorted(hits.items(), key=lambda kv: words[kv[0]])


def split2(word, table, words):
    """Readings of one ciphertext group as two English words run together."""
    hits = []
    for i in range(1, len(word)):
        a = dict_parses(word[:i], table, words)
        b = dict_parses(word[i:], table, words)
        if a and b and words[a[0][0]] < COMMON and words[b[0][0]] < COMMON:
            hits.append((a[0][0] + " " + b[0][0], a[0][1] + ("/",) + b[0][1],
                         words[a[0][0]] + words[b[0][0]]))
    return sorted(hits, key=lambda h: h[2])


def edits1(word):
    out = set()
    for i in range(len(word) + 1):
        for c in KEYCHARS:
            out.add(("insert %s at %d" % (c, i), word[:i] + c + word[i:]))
    for i in range(len(word)):
        out.add(("delete %s at %d" % (word[i], i), word[:i] + word[i + 1:]))
        for c in KEYCHARS:
            if c != word[i]:
                out.add(("%s->%s at %d" % (word[i], c, i), word[:i] + c + word[i + 1:]))
    return out


def main():
    words = load_words()
    cwords = [w.strip(",") for w in CIPHERTEXT.split()]
    report = []
    lines = []
    plain = []
    for cw in cwords:
        exact = dict_parses(cw, KEY, words)
        loose = dict_parses(cw, LOOSE, words)
        entry = {"cipher": cw,
                 "fitted_key_words": [[s, list(t)] for s, t in exact],
                 "loose_table_words": [[s, list(t)] for s, t in loose[:8]],
                 "loose_table_count": len(loose)}
        lines.append("%-12s fitted: %-40s loose(%d): %s" % (
            cw, ", ".join("%s=%s" % (s, "|".join(t)) for s, t in exact) or "-- none --",
            len(loose), ", ".join(s for s, _ in loose[:8])))
        if not exact:
            two = split2(cw, KEY, words)
            if two:
                entry["two_word_readings"] = [[s, list(t)] for s, t, _ in two]
                lines.append("    as two words: " + ", ".join(
                    "%s=%s" % (s, "|".join(t)) for s, t, _ in two))
                plain.append(two[0][0])
                report.append(entry)
                continue
            fixes = {}
            for desc, e in edits1(cw):
                for s, t in dict_parses(e, KEY, words):
                    fixes.setdefault(s, (desc, e, t))
            ranked = sorted(fixes.items(), key=lambda kv: words[kv[0]])[:10]
            entry["one_edit_fixes"] = [[s, d, e, list(t)] for s, (d, e, t) in ranked]
            lines.append("    one-edit fixes (fitted key): " + "; ".join(
                "%s (%s -> %s)" % (s, d, e) for s, (d, e, t) in ranked))
            lfix = {}
            for desc, e in edits1(cw):
                for s2, t in dict_parses(e, LOOSE, words):
                    lfix.setdefault(s2, (desc, e, t))
            lranked = sorted(lfix.items(), key=lambda kv: words[kv[0]])[:12]
            entry["one_edit_fixes_loose"] = [[s2, d, e, list(t)] for s2, (d, e, t) in lranked]
            lines.append("    one-edit fixes (loose table): " + "; ".join(
                "%s (%s -> %s)" % (s2, d, e) for s2, (d, e, t) in lranked))
            plain.append(CONTEXT.get(cw, ranked[0][0] if ranked else "?"))
        else:
            plain.append(exact[0][0])
        report.append(entry)
    lines.append("")
    lines.append("Best reading: " + " ".join(plain))
    # word list for the in-page decoder
    top = [w for w, r in sorted(words.items(), key=lambda kv: kv[1]) if r < 10000]
    with open(os.path.join(ROOT, "results", "words_top10k.js"), "w") as f:
        f.write("// Norvig count_1w top-10000 words (rank order), for the page decoder\n")
        f.write("const WORDS = " + json.dumps(" ".join(top)) + ".split(' ');\n")
    txt = "\n".join(lines)
    print(txt)
    os.makedirs(os.path.join(ROOT, "results"), exist_ok=True)
    with open(os.path.join(ROOT, "results", "decode.txt"), "w") as f:
        f.write(txt + "\n")
    with open(os.path.join(ROOT, "results", "decode.json"), "w") as f:
        json.dump({"ciphertext": CIPHERTEXT, "key": KEY, "loose": LOOSE,
                   "words": report, "best_reading": " ".join(plain)}, f,
                  ensure_ascii=False, indent=1)


if __name__ == "__main__":
    sys.exit(main())
