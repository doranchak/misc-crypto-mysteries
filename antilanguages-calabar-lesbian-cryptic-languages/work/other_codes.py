#!/usr/bin/env python3
"""Checks for the other rule-based / word-list cryptolects discussed in the report.

Run from this folder:  python3 other_codes.py > ../results/other_codes_verification.txt
Writes harman_glossary.json (Harman 1567 'pelting speech' word list, parsed from the
Project Gutenberg #56307 text in ../src/).
"""
import json
import re

SRC = "../src/gutenberg_56307_Awdeley_Harman.txt"


# --------------------------------------------------------------------------- Harman 1567
def parse_harman():
    lines = open(SRC, encoding="utf-8").read().split("\n")
    start = next(i for i, l in enumerate(lines) if l == " Nab,")
    end = next(i for i, l in enumerate(lines) if "the deuyll take thée." in l)
    block = lines[start:end + 1]
    entries = []
    term = None
    for l in block:
        if not l.strip() or l.strip().startswith("[Footnote") or "Footnote" in l:
            continue
        if l.startswith("   "):            # gloss line (3-space indent)
            if term is not None:
                g = re.sub(r"\{\d+\}|\[\d+\]|_", "", l).strip().rstrip(".")
                entries.append((term, g))
                term = None
        else:                              # term line (1-space indent), may hold 'term, gloss' inline
            t = re.sub(r"\[leaf[^\]]*\]|\[\d+\]|\{\d+\}", "", l).strip()
            m = re.match(r"(.+?),\s+(.+)$", t)
            if m and not t.endswith(","):
                entries.append((m.group(1).strip(), m.group(2).strip().rstrip(".")))
                term = None
            else:
                term = t.rstrip(",").strip()
    return entries


# words used in the cant passages that Harman's list gives only under a variant spelling
# or not at all (glosses from Harman's own interlinear translation, Awdeley 1561/65,
# and B.E., New Dictionary of the Canting Crew, c.1698) -- marked as such in the report.
EXTRA = {
    "lipken": "a house to lie in (Harman: Lypken)",
    "lypped": "lain (from lip, to lie down)",
    "couched": "laid down (to couch a hogshead = to lie down and sleep)",
    "trine": "hang (Harman: tryninge = hanging)",
    "wapping": "copulating (B.E.: wap = to lie with a woman)",
    "jockam": "penis (B.E.: jockum)", "iockam": "penis (B.E.: jockum)",
    "dokte": "deflowered (B.E.: dock = to lie with a woman)",
    "dell": "a young girl not yet deflowered (Harman's rogue degree 'Dell')",
    "pryge": "to ride (Harman: to prygge)", "praunce": "a horse (Harman: a prauncer)",
    "byngd": "went (Harman: bynge a waste = go you hence)",
    "fylcht": "robbed (Harman: to fylche = to rob)",
    "fylch man": "a staff, a 'filchman' (Harman's rogues carry a staff with a hook)",
    "cofe": "a man, fellow (Harman: cofe / cuffin)",
    "nosegent": "a nun (Harman: nosegent)", "patrico": "a priest (Harman: patrico)",
    "famble": "hand (Harman: fambles)",
}

PATRICO = ("There was a proude patrico and a nosegent, he tooke his Iockam in his famble, "
           "and a wappinge he went, he dokte the Dell, hee pryge to praunce, he byngd a waste "
           "into the darke mans, he fylcht the Cofe, with out any fylch man.")


# --------------------------------------------------------------------------- back slang
def back(word):
    return word[::-1]


MAYHEW = [("police", "esclop"), ("policeman", "namesclop"), ("penny", "yenep"),
          ("good", "doog"), ("no", "on"), ("bed", "deb"), ("pot of beer", "top o' reeb"),
          ("old woman", "dillo nemo"), ("two", "owt"), ("three", "erth"), ("ten", "net"),
          ("hippopotamus", "musatoppop"), ("equestrian", "nirtseque"), ("lot", "tol"),
          ("bad", "dab")]


# --------------------------------------------------------------------------- Indonesian play languages
V = "aeiou"


def ong_ong(word):
    """de Vries 1989 / Bahasa Binan '-ong' pattern: penultimate vowel -> e,
    keep the consonants after it, replace the last vowel and everything after with 'ong'."""
    w = word.lower()
    groups = [m.span() for m in re.finditer(r"[aeiou]+", w)]   # vowel groups ('ua' in perempuan)
    if len(groups) < 2:
        return w
    (p0, p1), (l0, _) = groups[-2], groups[-1]
    return w[:p0] + "e" + w[p1:l0] + "ong"


def prokem(word):
    """de Vries 1989: insert 'ok' after the initial consonant cluster, keep the first vowel
    and the consonant after it, drop the rest (preman -> prokem)."""
    w = word.lower()
    m = re.match(r"([^aeiou]*)([aeiou])([^aeiou]?)", w)
    if not m:
        return w
    return m.group(1) + "ok" + m.group(2) + m.group(3)


def binan_infix(word):
    """Bahasa Binan '-in-' pattern (Wikipedia): infix -in- after the first consonant,
    then drop the final syllable: banci -> b-in-anci -> binan(ci) -> binan."""
    w = word.lower()
    m = re.match(r"([^aeiou]*)(.*)$", w)
    x = m.group(1) + "in" + m.group(2)
    vpos = [i for i, c in enumerate(x) if c in V]
    # drop the final syllable = its onset consonant (or digraph ng/ny/sy/kh) + the rest
    cut = vpos[-1]
    if x[cut - 2:cut] in ("ng", "ny", "sy", "kh"):
        cut -= 2
    elif cut > 0 and x[cut - 1] not in V:
        cut -= 1
    return x[:cut]


def main():
    g = parse_harman()
    json.dump([{"cant": t, "english": e} for t, e in g], open("harman_glossary.json", "w"),
              ensure_ascii=False, indent=0)
    print(f"Harman 1567 glossary parsed: {len(g)} entries -> work/harman_glossary.json")
    for t, e in g[:6]:
        print(f"   {t!r:28s} -> {e}")
    print("   ...")
    for t, e in g[-4:]:
        print(f"   {t!r:28s} -> {e}")

    # coverage of the untranslated 'proud patrico' passage
    gl = {}
    for t, e in g:
        gl.setdefault(t.lower().replace("a ", "", 1) if t.lower().startswith("a ") else t.lower(), e)
    gl.update(EXTRA)
    toks = re.findall(r"[A-Za-z]+", PATRICO)
    cant_like = ["patrico", "nosegent", "iockam", "famble", "wappinge", "dokte", "dell", "pryge",
                 "praunce", "byngd", "darke mans", "fylcht", "cofe", "fylch man"]
    print("\nUntranslated passage (Harman: 'not meaninge to Englyshe the same'):")
    print("   " + PATRICO)
    for w in cant_like:
        key = w.replace("wappinge", "wapping").replace("darke mans", "the darkemans")
        hit = gl.get(key) or gl.get(w)
        print(f"   {w:12s} -> {hit}")

    print("\nBack slang (Mayhew 1851): strict letter reversal vs Mayhew's spelling")
    for eng, may in MAYHEW:
        strict = " ".join(back(x) for x in eng.split())
        print(f"   {eng:13s} strict: {strict:14s} Mayhew: {may:14s} {'=' if strict.replace(' ', '') == may.replace(' ', '').replace(chr(39), '') else '~ (rough/phonetic)'}")

    print("\nIndonesian play languages (de Vries 1989; Wikipedia 'Bahasa Binan')")
    for w, exp in [("banci", "bencong"), ("laki", None), ("sakit", None), ("perempuan", None)]:
        o = ong_ong(w)
        print(f"   Ong-ong  {w:10s} -> {o:10s}" + (f" expected {exp}: {'OK' if o == exp else 'DIFF'}" if exp else ""))
    for w, exp in [("preman", "prokem"), ("bapak", "bokap")]:
        o = prokem(w)
        print(f"   Prokem   {w:10s} -> {o:10s} expected {exp}: {'OK' if o == exp else 'DIFF'}")
    for w, exp in [("banci", "binan")]:
        o = binan_infix(w)
        print(f"   -in-     {w:10s} -> {o:10s} expected {exp}: {'OK' if o == exp else 'DIFF'}")


if __name__ == "__main__":
    main()
