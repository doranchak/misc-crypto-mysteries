#!/usr/bin/env python3
"""Build index.html for r/codes 1yv67s9, "Can anyone help me decode this
unusual symbol cipher? (Spanish text)".

The cipher is a home-made monoalphabetic substitution: every Spanish letter
is a 1-3 character Unicode "look-alike" token (A = Δ_4, E = ⳨3, N = ₦₦ ...),
tokens separated by single spaces, word spaces dropped, punctuation kept.

Inputs (all in --src, default: this folder):
  transcription.txt  the posted tokens, one paragraph per line
  readable.txt       the decrypt with word breaks/accents restored, one
                     paragraph per line; every non-space character lines up
                     with exactly one token
  translation.txt    English translation, one paragraph per line
The files here are the full message. The builder still supports redaction:
a single [WITHHELD:n] token in transcription.txt lined up with "[…]" in
readable.txt/translation.txt is shown as a withheld box.

    python3 build_report.py            # -> index.html
"""
import argparse, html, json, os, re, unicodedata
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
ap = argparse.ArgumentParser()
ap.add_argument("--src", default=HERE)
ap.add_argument("--out", default=os.path.join(HERE, "index.html"))
args = ap.parse_args()


def lines(name):
    with open(os.path.join(args.src, name), encoding="utf-8") as f:
        return [l.rstrip("\n") for l in f if l.strip()]


PARAS = [l.split() for l in lines("transcription.txt")]
READ = lines("readable.txt")
TRANS = lines("translation.txt")
with open(os.path.join(HERE, "token_counts.json"), encoding="utf-8") as f:
    FULL_COUNTS = json.load(f)   # counts over the FULL posted text (1,234 tokens)

# ------------------------------------------------------------------ the key
# (plaintext, main token, variant spellings, what the characters are, status)
KEY = [
    ("A", "Δ_4", ["Δ_.-"], "Greek capital Delta (an A with no crossbar) + digit 4 (leetspeak A). The very first token is Δ_.- instead, and “.-” is Morse code for A.", "confirmed"),
    ("B", "₿₿", [], "Bitcoin sign, twice", "confirmed"),
    ("C", "☾¢", [], "last-quarter moon (a C shape) + cent sign", "confirmed"),
    ("D", "₫₫", [], "Vietnamese dong sign, twice", "confirmed"),
    ("E", "⳨3", ["⳨_3"], "Coptic symbol tau-ro (drawn like ₽ in the Canva font) + digit 3 (leetspeak E)", "confirmed"),
    ("F", "₣₣", [], "French franc sign, twice", "confirmed"),
    ("G", "Ꮹ₲", ["Ꮹ_₲"], "Cherokee letter WA (shaped like a G) + guarani sign", "confirmed"),
    ("H", "Ħ_Ħ", [], "H with stroke, twice", "confirmed"),
    ("I", "҂1", [], "Cyrillic thousands sign + digit 1 (leetspeak I)", "confirmed"),
    ("J", "ɉ_ɉ", [], "j with stroke, twice", "confirmed"),
    ("L", "Ⱡ_Ⱡ", [], "L with double bar, twice", "confirmed"),
    ("M", "⸸Ⱡ", ["⸸_Ⱡ"], "turned dagger (an upside-down †) + L with double bar (no obvious likeness to M)", "confirmed"),
    ("N", "₦₦", [], "Nigerian naira sign, twice", "confirmed"),
    ("Ñ", "ꙉ_Ñ", [], "Cyrillic djerv + a plain Ñ", "confirmed"),
    ("O", "Ꚛ_Ø", [], "Cyrillic crossed O + O with stroke", "confirmed"),
    ("P", "Ꝕ_Ƥ", [], "P with squirrel tail + P with hook", "confirmed"),
    ("Q", "Ꚛ_Ҩ", [], "crossed O + Abkhasian ha (a q-like hook); always followed by U", "confirmed"),
    ("R", "Ɽ_Ɽ", [], "R with tail, twice", "confirmed"),
    ("S", "⳨)", [], "tau-ro + right parenthesis. Not a variant of ⳨3 (E): the two never swap and S/E both read correctly everywhere", "confirmed"),
    ("T", "☨₮", ["☨_₮"], "cross of Lorraine (a T with two bars) + Mongolian tugrik sign", "confirmed"),
    ("U", "Ꙋ_Ц", [], "Cyrillic monograph uk + tse (Ц is the “U” of faux-Cyrillic fancy text)", "confirmed"),
    ("V", "⳨V", ["⳨_V"], "tau-ro + plain V", "confirmed"),
    ("W", "Щ_Щ", [], "Cyrillic shcha, twice (Щ is the “W” of faux-Cyrillic fancy text). Seen once, inside an emoticon", "probable"),
    ("X", "Ж_Ж", [], "Cyrillic zhe, twice (faux-Cyrillic X); once, in “ex amiga”", "confirmed"),
    ("Y", "Ɏ_Ɏ", [], "Y with stroke, twice", "confirmed"),
    ("Z", "乙_乙", [], "CJK ideograph 乙, twice (the “Z” of faux-Japanese fancy text)", "confirmed"),
]
PUNCT = [
    (",", "⸱", "word-separator middle dot, used as a comma", "confirmed"),
    ("¿", "⸮¿", "reversed question mark + inverted question mark", "confirmed"),
    ("?", "‽?", "interrobang + question mark", "confirmed"),
    ("—", "⸻", "three-em dash", "confirmed"),
    ("«", "⟪", "double angle bracket (opening guillemet)", "confirmed"),
    ("»", "⟫", "double angle bracket (closing guillemet)", "confirmed"),
    ("⸮", "⸮⸮", "two reversed question marks, the eyes of the emoticon ⸮w⸮", "probable"),
    (";", "⸵", "turned semicolon; ⸵ ⸵ = “;;”, a crying face", "probable"),
]
DEC = {}
for p, tok, var, _, _ in KEY:
    for t in [tok] + var:
        DEC[t] = p.lower()
for p, tok, _, _ in PUNCT:
    DEC[tok] = p
DEC_JS = {t.replace("_", ""): v for t, v in DEC.items()}
ENC_JS = {p.lower(): tok for p, tok, _, _, _ in KEY}
ENC_JS.update({p: tok for p, tok, _, _ in PUNCT if p not in "⸮;"})
ENC_JS[";"] = "⸵"

# Typical Spanish letter frequencies, % (Wikipedia, "Letter frequency",
# Spanish column).
SPANISH = {"a": 12.53, "b": 1.42, "c": 4.68, "d": 5.86, "e": 13.68, "f": 0.69, "g": 1.01,
           "h": 0.70, "i": 6.25, "j": 0.44, "k": 0.02, "l": 4.97, "m": 3.15, "n": 6.71,
           "ñ": 0.31, "o": 8.68, "p": 2.51, "q": 0.88, "r": 6.87, "s": 7.98, "t": 4.63,
           "u": 3.93, "v": 0.90, "w": 0.01, "x": 0.22, "y": 0.90, "z": 0.52}

# ------------------------------------------------------------------ checks
WITHHELD = [t for p in PARAS for t in p if t.startswith("[WITHHELD")]
n_withheld = sum(int(t.split(":")[1].rstrip("]")) for t in WITHHELD)


def fold(ch):
    if ch in "ñÑ":
        return "ñ"
    return unicodedata.normalize("NFD", ch)[0].lower()


ALIGNED = []          # per paragraph: list of words, each a list of (token, shown char)
for pi, (toks, read) in enumerate(zip(PARAS, READ)):
    pos, words = 0, []
    for w in read.split():
        if w == "[…]":
            assert toks[pos].startswith("[WITHHELD"), (pi, pos, toks[pos])
            words.append([(toks[pos], "[…]")])
            pos += 1
            continue
        cells = []
        for ch in w:
            tok = toks[pos]
            got = DEC.get(tok)
            assert got is not None, ("unknown token", tok)
            want = fold(ch) if ch.isalpha() and ch != "w" else ch
            if tok == "Щ_Щ":
                want = "w"
            if ch == "⸵":          # turned semicolon kept as-is in readable.txt
                want = ";"
            assert got == want, (pi, pos, tok, got, ch)
            cells.append((tok, ch))
            pos += 1
        words.append(cells)
    assert pos == len(toks), (pi, pos, len(toks))
    ALIGNED.append(words)

total = sum(FULL_COUNTS.values())
letter_counts = Counter()
for tok, n in FULL_COUNTS.items():
    v = DEC[tok]
    if v.isalpha():
        letter_counts[v] += n
n_letters = sum(letter_counts.values())
n_distinct = len(FULL_COUNTS)
n_variant = sum(1 for t in FULL_COUNTS if t not in [k[1] for k in KEY] + [p[1] for p in PUNCT])

# ------------------------------------------------------------------ chart data
CHART = []
for p, tok, *_ in KEY:
    l = p.lower()
    CHART.append({"l": p, "tok": tok, "n": letter_counts[l],
                  "obs": round(100 * letter_counts[l] / n_letters, 2), "exp": SPANISH[l]})
CHART.sort(key=lambda d: -d["obs"])

# ------------------------------------------------------------------ html bits
E = html.escape


def key_rows():
    out = []
    for p, tok, var, what, status in KEY:
        l = p.lower()
        n = sum(FULL_COUNTS.get(t, 0) for t in [tok] + var)
        vtxt = ", ".join(f"<code>{E(v)}</code> ×{FULL_COUNTS.get(v, 0)}" for v in var) or ""
        badge = "" if status == "confirmed" else ' <span class="tag prob">probable</span>'
        out.append(
            f'<tr data-l="{E(l)}"><td class="L">{E(p)}</td><td class="tk">{E(tok)}</td>'
            f'<td class="n">{n}</td><td class="n">{100 * n / n_letters:.1f}</td><td class="n">{SPANISH[l]:.1f}</td>'
            f'<td>{vtxt}</td><td class="what">{E(what)}{badge}</td></tr>')
    for p, tok, what, status in PUNCT:
        n = FULL_COUNTS.get(tok, 0)
        badge = "" if status == "confirmed" else ' <span class="tag prob">probable</span>'
        out.append(
            f'<tr data-l="{E(p)}"><td class="L">{E(p)}</td><td class="tk">{E(tok)}</td>'
            f'<td class="n">{n}</td><td class="n">–</td><td class="n">–</td><td></td><td class="what">{E(what)}{badge}</td></tr>')
    return "\n".join(out)


def para_html(i):
    return E(READ[i]).replace("[…]", '<span class="wh">[…]</span>')


def trans_html(i):
    return E(TRANS[i]).replace("[…]", '<span class="wh">[…]</span>')


answer_es = "\n".join(f"<p>{para_html(i)}</p>" for i in range(len(READ)))
answer_en = "\n".join(f"<p>{trans_html(i)}</p>" for i in range(len(TRANS)))

redacted = n_withheld > 0
note_withheld = (
    f'<div class="cn"><b>Content note.</b> The decrypt is a private love letter from a school student '
    f'(it talks about recess and school), and one passage describes self-harm. That passage '
    f'({n_withheld} symbols, shown as <span class="wh">[…]</span>) is left out of this page and its files. '
    f'The key on this page still decodes the original Reddit post. If you or someone you know is struggling, '
    f'<a href="https://findahelpline.com/">findahelpline.com</a> lists free, confidential help lines by country '
    f'(in Chile: <b>*4141</b>).</div>'
    if redacted else
    '<div class="cn"><b>Content note.</b> The decrypt is a private love letter from a school student, and one '
    'passage describes self-harm. If you or someone you know is struggling, '
    '<a href="https://findahelpline.com/">findahelpline.com</a> lists free, confidential help lines by country '
    '(in Chile: <b>*4141</b>).</div>')

VIS = {"paras": ALIGNED, "dec": DEC}

page = open(os.path.join(HERE, "template.html"), encoding="utf-8").read()
repl = {
    "%%ANSWER_ES%%": answer_es,
    "%%ANSWER_EN%%": answer_en,
    "%%CONTENT_NOTE%%": note_withheld,
    "%%KEY_ROWS%%": key_rows(),
    "%%N_TOKENS%%": f"{total:,}",
    "%%N_LETTERS%%": f"{n_letters:,}",
    "%%N_DISTINCT%%": str(n_distinct),
    "%%N_VARIANT%%": str(n_variant),
    "%%N_WITHHELD%%": str(n_withheld),
    "%%VIS_JSON%%": json.dumps(VIS, ensure_ascii=False),
    "%%CHART_JSON%%": json.dumps(CHART, ensure_ascii=False),
    "%%DEC_JSON%%": json.dumps(DEC_JS, ensure_ascii=False),
    "%%ENC_JSON%%": json.dumps(ENC_JS, ensure_ascii=False),
    "%%CT_JSON%%": json.dumps("\n\n".join(" ".join(p) for p in PARAS), ensure_ascii=False),
    "%%TRANSCRIPTION%%": E("\n\n".join(" ".join(p) for p in PARAS)),
}
for k, v in repl.items():
    assert k in page, k
    page = page.replace(k, v)
# <!--R-->...<!--/R--> = wording that only applies to a redacted build
page = re.sub(r"<!--R-->(.*?)<!--/R-->", (lambda m: m.group(1)) if redacted else "", page, flags=re.S)
with open(args.out, "w", encoding="utf-8") as f:
    f.write(page)
print("wrote", args.out, "| tokens", total, "letters", n_letters, "distinct", n_distinct,
      "variants", n_variant, "withheld", n_withheld)
