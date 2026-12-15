"""Book-cipher style extraction rules applied to the resolved references; each output
is scored with AZdecrypt's English 4-gram table and compared with shuffles of itself
(z > ~4 would indicate ordered language). Outputs saved to results/extraction.json;
only scores are printed."""
import json, os, sys, random, re, statistics
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bible import load, verse, nverses, expand, HERE
from numstream import stream
LM = open(sys.argv[1], "rb").read()          # 26^4 bytes
def score(s):
    s = re.sub("[^A-Z]", "", s.upper())
    if len(s) < 4: return None
    t = 0
    for i in range(len(s) - 3):
        a, b, c, d = (ord(x) - 65 for x in s[i:i + 4])
        t += LM[((a * 26 + b) * 26 + c) * 26 + d]
    return t / (len(s) - 3)
def z(s, n=400):
    """letter strings: shuffle letters; word lists (joined by spaces): shuffle word order"""
    if " " in s:
        L = s.split(); obs = score("".join(L)); sh = []
        for _ in range(n):
            random.shuffle(L); sh.append(score("".join(L)))
        return obs, (obs - statistics.mean(sh)) / (statistics.pstdev(sh) or 1)
    s = re.sub("[^A-Z]", "", s.upper())
    if len(s) < 8: return None, None
    obs = score(s); L = list(s); sh = []
    for _ in range(n):
        random.shuffle(L); sh.append(score("".join(L)))
    return obs, (obs - statistics.mean(sh)) / (statistics.pstdev(sh) or 1)
B = load()
D = json.load(open(os.path.join(HERE, "..", "data", "refs.json")))
words = lambda t: re.findall(r"[A-Za-zÆæ]+", t)
rules = {}
def add(name, ad, s): rules.setdefault(name, {})[ad] = s
for ad in range(1, 6):
    refs = [r for r in D["refs"] if r["ad"] == ad and r["book"] and r["raw"][0] != '"']
    # verses actually cited (whole chapters -> first verse only, so they do not swamp the text)
    cited = []
    for r in refs:
        if r["vs"] is None:
            cited.append((r["book"], r["ch"], 1))
        else:
            cited += expand(dict(r, ch2=None))
    vt = [verse(B, *c) or "" for c in cited]
    add("first letter of each cited verse", ad, "".join(w[0] for t in vt for w in words(t)[:1]))
    add("last letter of each cited verse", ad, "".join(words(t)[-1][-1] for t in vt if words(t)))
    add("first word of each cited verse", ad, " ".join(words(t)[0] for t in vt if words(t)))
    add("last word of each cited verse", ad, " ".join(words(t)[-1] for t in vt if words(t)))
    add("n-th word of n-th cited verse (Piper)", ad, " ".join((words(t)[i % max(1, len(words(t)))]) for i, t in enumerate(vt) if words(t)))
    add("initial of n-th word of n-th verse", ad, "".join((words(t)[i % max(1, len(words(t)))][0]) for i, t in enumerate(vt) if words(t)))
    # verse number used as letter / word index into the chapter text
    lt, wt = "", ""
    for r in refs:
        chap = " ".join(verse(B, r["book"], r["ch"], v) or "" for v in range(1, nverses(B, r["book"], r["ch"]) + 1))
        letters = re.sub("[^A-Za-z]", "", chap); ws = words(chap)
        for x in (r["vs"] or []):
            for v in (x if isinstance(x, list) else [x]):
                if v <= len(letters): lt += letters[v - 1]
                if v <= len(ws): wt += ws[v - 1][0]
    add("verse number = letter index in chapter", ad, lt)
    add("verse number = word index in chapter (initial)", ad, wt)
    add("initial letters of the book names", ad, "".join(r["book"].lstrip("0123456789")[0] for r in refs))
    nums = stream(ad)[0]
    add("numbers mod 26 as A1Z26", ad, "".join(chr(65 + (n - 1) % 26) for n in nums))
    add("numbers <= 26 as A1Z26 (others dropped)", ad, "".join(chr(64 + n) for n in nums if 1 <= n <= 26))
# English reference value
eng = re.sub("[^A-Z]", "", open(sys.argv[2], encoding="utf-8", errors="ignore").read()[60000:62000].upper())
out = {"english_reference_score": score(eng), "rules": {}}
print("English prose 4-gram score per letter: %.1f" % score(eng))
# calibration: what a real hidden message would give in the same tests
raw = open(sys.argv[2], encoding="utf-8", errors="ignore").read()[80000:120000]
ew = re.findall(r"[A-Za-z]+", raw)[:709]
c_words = z(" ".join(ew)); c_lett = z("".join(ew)[:709]); c_short = z("".join(ew)[:234])
out["calibration"] = dict(words709=c_words, letters709=c_lett, letters234=c_short)
print("calibration (English): 709 words z=%+.1f, 709 letters z=%+.1f, 234 letters z=%+.1f" % (c_words[1], c_lett[1], c_short[1]))
for name, per in rules.items():
    sep = " " if " " in "".join(per.values()) else ""
    allt = sep.join(per[a] for a in sorted(per))
    o, zz = z(allt)
    out["rules"][name] = dict(texts=per, score=o, z=zz, n=len(allt.split()) if sep else len(re.sub("[^A-Z]", "", allt.upper())), unit="words" if sep else "letters")
    print(f"{name:50s} n={out['rules'][name]['n']:5d} {out['rules'][name]['unit']:7s} score={o:6.1f} z={zz:+5.1f}")
json.dump(out, open(os.path.join(HERE, "..", "results", "extraction.json"), "w"), indent=1)
