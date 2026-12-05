"""Build a normalised Swedish letter stream + n-gram log-prob tables from Gutenberg texts."""
import sys, glob, re, json, math, collections, pickle
src = sys.argv[1]; out = sys.argv[2]
ALPHA = "ABCDEFGHIJKLMNOPQRSTUVWXYZÅÄÖ"
texts = []
for f in sorted(glob.glob(src + "/pg*.txt")):
    t = open(f, encoding="utf-8", errors="ignore").read()
    a = t.find("*** START"); b = t.find("*** END")
    t = t[t.find("\n", a)+1:b] if a >= 0 and b > a else t
    texts.append(t)
raw = "\n".join(texts).upper()
raw = raw.replace("W", "V")  # old spelling hv/w; keep V
words = re.findall(r"[A-ZÅÄÖÉ]+", raw.replace("É", "E"))
stream = "".join(words)
stream = "".join(c for c in stream if c in ALPHA)
print("letters", len(stream), "words", len(words))
freq = collections.Counter(stream)
tot = sum(freq.values())
print(" ".join(f"{c}:{100*freq[c]/tot:.1f}" for c in sorted(ALPHA, key=lambda c: -freq[c])))
tables = {}
for n in (2, 3, 4):
    c = collections.Counter(stream[i:i+n] for i in range(len(stream)-n+1))
    tot = sum(c.values())
    floor = math.log10(0.01/tot)
    tables[n] = ({k: math.log10(v/tot) for k, v in c.items()}, floor)
wc = collections.Counter(words)
pickle.dump({"stream": stream, "tables": tables, "freq": {k: freq[k] for k in ALPHA}, "words": dict(wc.most_common(60000))}, open(out, "wb"))
